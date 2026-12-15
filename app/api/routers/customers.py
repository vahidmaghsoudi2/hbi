from typing import Optional, Any, Dict, List
import json
import uuid
from collections import defaultdict
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.deps import get_db, get_current_customer_id
from app.core.authorization import require_any_role
from app.models.user_role import ROLE_EDITOR, ROLE_ADMIN
from app.core.audit import audit_event
from app.interface.facades import CustomerFacade
from app.services.customer_service import CustomerService
from app.services.case_service import CaseService
from app.services.feedback_service import FeedbackService
from app.models.case import Case
from app.models.customer import Customer
from app.services.customer_service import normalize_iran_mobile
from app.services.follow_up_service import FollowUpService


router = APIRouter()

# Public guest bootstrap rate limit (process-local; Pilot hardening)
_guest_rate_limit: Dict[str, List[float]] = defaultdict(list)
_GUEST_RATE_WINDOW = 60  # seconds
_GUEST_RATE_MAX = 10


class CustomerCreateRequest(BaseModel):
    name: str
    family_name: Optional[str] = None
    mobile: Optional[str] = None


class GuestCreateRequest(BaseModel):
    name: str = "مهمان"
    concerns: Optional[str] = None


class ProfileFactCreateRequest(BaseModel):
    attribute_key: str
    value: Optional[str] = None
    value_state: str = "KNOWN"
    provenance: str = "CUSTOMER"
    reason: Optional[str] = None


class ProfileFactSupersedeRequest(BaseModel):
    value: Optional[str] = None
    value_state: str = "KNOWN"
    provenance: str = "CUSTOMER"
    reason: Optional[str] = None


class ProfileFactRevokeRequest(BaseModel):
    reason: Optional[str] = None


class IntakeRequest(BaseModel):
    """ثبت سریع مراجعه گالری — نام خانوادگی، نگرانی امروز، موبایل اختیاری."""
    name: str
    family_name: Optional[str] = None
    mobile: Optional[str] = None
    concerns: Optional[str] = Field(
        default=None,
        description="نیاز/دغدغه امروز؛ به موتور توصیه به‌صورت concerns پاس داده می‌شود",
    )
    skin_profile: Optional[str] = None
    guest: bool = False
    case_type: str = Field(
        default="OPEN",
        description="Consultation scope / Case type. Home Skin consultation sends SKIN.",
    )
    open_case: bool = Field(
        default=True,
        description="اگر true باشد یک Case OPEN برای همین مشتری ساخته می‌شود",
    )


def _to_dict(obj):
    if obj is None:
        return None
    if hasattr(obj, "__dict__"):
        return {k: v for k, v in vars(obj).items() if not k.startswith("_")}
    return obj


def _profile_fact_public(fact) -> Dict[str, Any]:
    return {
        "profile_fact_id": fact.profile_fact_id,
        "customer_id": fact.customer_id,
        "attribute_key": fact.attribute_key,
        "value": fact.value,
        "value_state": fact.value_state,
        "provenance": fact.provenance,
        "status": fact.status,
        "supersedes_fact_id": fact.supersedes_fact_id,
        "created_at": fact.created_at,
        "updated_at": fact.updated_at,
    }


def _customer_public(c) -> Dict[str, Any]:
    return {
        "customer_id": c.customer_id,
        "name": c.name,
        "family_name": getattr(c, "family_name", None),
        "mobile": c.mobile,
        "concerns": getattr(c, "concerns", None),
        "skin_profile": getattr(c, "skin_profile", None),
        "created_at": c.created_at.isoformat() if getattr(c, "created_at", None) else None,
        "updated_at": c.updated_at.isoformat() if getattr(c, "updated_at", None) else None,
    }


OPERATOR_PROFILE_SECTIONS = frozenset({
    "basic_identity",
    "skin_baseline",
    "hair_baseline",
    "scalp_baseline",
    "skin_concerns",
    "medical_history",
    "current_routine",
    "previous_products_treatments",
    "lifestyle_environment",
    "goals_preferences",
    "photos_documents",
    "consultations_followups",
    "data_governance",
})


class OperatorCustomerCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    family_name: Optional[str] = Field(default=None, max_length=120)
    mobile: Optional[str] = None
    guest: bool = False


class OperatorFollowUpRequest(BaseModel):
    case_id: Optional[str] = None
    scheduled_at: datetime
    recommendation_id: Optional[str] = None
    feedback_id: Optional[str] = None


class OperatorCustomerProfileRequest(BaseModel):
    profile: Dict[str, Any] = Field(default_factory=dict)
    reason: Optional[str] = None


def _operator_profile_document(raw: Optional[str]) -> Dict[str, Any]:
    if not raw:
        return {"schema_version": 1, "current": {}, "history": []}
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        parsed = None
    if isinstance(parsed, dict) and parsed.get("schema_version") == 1 and isinstance(parsed.get("history"), list):
        parsed.setdefault("current", {})
        return parsed
    # Preserve pre-existing free-text observations instead of overwriting them.
    return {
        "schema_version": 1,
        "current": {},
        "history": [],
        "legacy_observations": raw,
    }


@router.post("/operator", status_code=status.HTTP_201_CREATED)
async def create_operator_customer(
    data: OperatorCustomerCreateRequest,
    db: Session = Depends(get_db),
    operator: tuple = Depends(require_any_role(ROLE_EDITOR, ROLE_ADMIN)),
):
    """Create one durable customer record from the operator workspace."""
    service = CustomerService(db)
    try:
        mobile = normalize_iran_mobile(data.mobile)
        if data.guest:
            if mobile:
                raise HTTPException(status_code=422, detail="برای ثبت مراجعه بدون شماره، فیلد موبایل را خالی بگذارید.")
            customer = service.register_guest(
                name=data.name.strip(),
                family_name=data.family_name.strip() if data.family_name else None,
            )
        else:
            if not mobile:
                raise HTTPException(status_code=422, detail="شماره موبایل برای ثبت مشتری الزامی است؛ برای مراجعه بدون شماره، ثبت مهمان را انتخاب کنید.")
            if service.find_by_mobile(mobile):
                raise HTTPException(status_code=409, detail="این شماره موبایل قبلاً برای مشتری دیگری ثبت شده است.")
            customer = service.register_customer(
                name=data.name.strip(),
                family_name=data.family_name,
                mobile=mobile,
            )
        db.commit()
        audit_event(
            "operator_customer_created",
            customer_id=operator[0],
            path="/api/v1/customers/operator",
            outcome="ok",
            detail=customer.customer_id,
            extra={"target_customer_id": customer.customer_id, "mobile_present": bool(mobile)},
        )
        return _customer_public(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="این شماره موبایل هم‌زمان در پرونده دیگری ثبت شده است.")
    except ValueError as exc:
        db.rollback()
        message = str(exc)
        conflict = "قبلاً" in message or "تکرار" in message or "چند پرونده" in message
        raise HTTPException(status_code=409 if conflict else 422, detail=message)


@router.get("/operator-search")
async def operator_search_customer(
    mobile: Optional[str] = Query(default=None),
    family_name: Optional[str] = Query(default=None),
    customer_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    operator: tuple = Depends(require_any_role(ROLE_EDITOR, ROLE_ADMIN)),
):
    """Operator lookup by mobile, family name, or exact internal customer ID."""
    try:
        supplied_mobile = normalize_iran_mobile(mobile) if mobile and mobile.strip() else None
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    supplied_family = (family_name or "").strip().casefold()
    supplied_customer_id = (customer_id or "").strip()
    if not supplied_mobile and not supplied_family and not supplied_customer_id:
        raise HTTPException(status_code=422, detail="شماره موبایل، نام خانوادگی یا شناسه پرونده را وارد کنید.")

    query = db.query(Customer)
    if supplied_mobile:
        # Check the number globally before applying optional name or ID filters.
        mobile_matches = []
        for candidate in query.order_by(Customer.family_name, Customer.name).all():
            try:
                candidate_mobile = normalize_iran_mobile(candidate.mobile)
            except ValueError:
                continue
            if candidate_mobile == supplied_mobile:
                mobile_matches.append(candidate)
        duplicate_mobile = len(mobile_matches) > 1
        if duplicate_mobile:
            matches = mobile_matches
        else:
            matches = [
                item for item in mobile_matches
                if (not supplied_family or supplied_family in (item.family_name or "").strip().casefold())
                and (not supplied_customer_id or supplied_customer_id == item.customer_id)
            ]
    else:
        if supplied_customer_id:
            query = query.filter(Customer.customer_id == supplied_customer_id)
        candidates = query.order_by(Customer.family_name, Customer.name).all()
        matches = []
        for candidate in candidates:
            if supplied_family:
                stored_family = (candidate.family_name or "").strip().casefold()
                if supplied_family not in stored_family:
                    continue
            matches.append(candidate)
        duplicate_mobile = False

    public_matches = [_customer_public(item) for item in matches[:50]]
    if len(matches) == 1:
        return {"found": True, "customer": public_matches[0], "matches": public_matches, "ambiguous": False, "duplicate_mobile": False}
    return {
        "found": False,
        "customer": None,
        "matches": public_matches,
        "ambiguous": len(matches) > 1,
        "duplicate_mobile": duplicate_mobile,
    }


@router.get("/operator/{target_customer_id}/profile")
async def get_operator_customer_profile(
    target_customer_id: str,
    db: Session = Depends(get_db),
    operator: tuple = Depends(require_any_role(ROLE_EDITOR, ROLE_ADMIN)),
):
    customer = db.get(Customer, target_customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    cases = (
        db.query(Case)
        .filter(Case.customer_id == target_customer_id)
        .order_by(Case.created_at.desc())
        .all()
    )
    follow_up_service = FollowUpService(db)
    case_history = []
    for case in cases:
        followups = follow_up_service.list_by_case(case.case_id)
        case_history.append({
            "case_id": case.case_id,
            "case_type": case.case_type,
            "created_at": case.created_at.isoformat() if case.created_at else None,
            "updated_at": case.updated_at.isoformat() if case.updated_at else None,
            "consultation_context": CaseService(db).get_consultation_context(case.case_id),
            "followups": [{
                "follow_up_id": item.follow_up_id,
                "scheduled_at": item.scheduled_at.isoformat() if item.scheduled_at else None,
                "status": item.status,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            } for item in followups],
        })
    standalone_followups = [
        {
            "follow_up_id": item.follow_up_id,
            "customer_id": item.customer_id,
            "case_id": None,
            "scheduled_at": item.scheduled_at.isoformat() if item.scheduled_at else None,
            "status": item.status,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in follow_up_service.list_by_customer(target_customer_id)
        if item.case_id is None
    ]
    return {
        "customer": _customer_public(customer),
        "profile": _operator_profile_document(customer.observations),
        "cases": case_history,
        "customer_followups": standalone_followups,
    }




@router.post("/operator/{target_customer_id}/follow-ups", status_code=status.HTTP_201_CREATED)
async def create_operator_customer_follow_up(
    target_customer_id: str,
    data: OperatorFollowUpRequest,
    db: Session = Depends(get_db),
    operator: tuple = Depends(require_any_role(ROLE_EDITOR, ROLE_ADMIN)),
):
    customer = db.get(Customer, target_customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    if data.case_id:
        case = db.get(Case, data.case_id)
        if case is None or case.customer_id != target_customer_id:
            raise HTTPException(status_code=404, detail="جلسه مشاوره متعلق به این مشتری پیدا نشد.")
    try:
        item = FollowUpService(db).create(
            customer_id=target_customer_id,
            case_id=data.case_id,
            recommendation_id=data.recommendation_id,
            feedback_id=data.feedback_id,
            scheduled_at=data.scheduled_at,
            actor_id=operator[0],
        )
        db.commit()
        audit_event(
            "operator_customer_follow_up_created",
            customer_id=operator[0],
            path=f"/api/v1/customers/operator/{target_customer_id}/follow-ups",
            outcome="ok",
            detail=item.follow_up_id,
            extra={"target_customer_id": target_customer_id, "case_id": data.case_id, "scheduled_at": data.scheduled_at.isoformat()},
        )
        return {
            "follow_up_id": item.follow_up_id,
            "case_id": item.case_id,
            "customer_id": item.customer_id,
            "scheduled_at": item.scheduled_at.isoformat(),
            "status": item.status,
        }
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc))


@router.put("/operator/{target_customer_id}/profile")
async def save_operator_customer_profile(
    target_customer_id: str,
    data: OperatorCustomerProfileRequest,
    db: Session = Depends(get_db),
    operator: tuple = Depends(require_any_role(ROLE_EDITOR, ROLE_ADMIN)),
):
    customer = db.get(Customer, target_customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    unknown_sections = set(data.profile) - OPERATOR_PROFILE_SECTIONS
    if unknown_sections:
        raise HTTPException(
            status_code=422,
            detail={"message": "Unsupported customer profile sections", "sections": sorted(unknown_sections)},
        )
    operator_id = operator[0]
    document = _operator_profile_document(customer.observations)
    previous = document.get("current", {})
    snapshot = {
        "profile_version_id": "CP-" + uuid.uuid4().hex,
        "saved_at": datetime.now(timezone.utc).isoformat(),
        "actor_id": operator_id,
        "actor_roles": sorted(operator[1]),
        "reason": data.reason,
        "profile": data.profile,
    }
    document["history"].append(snapshot)
    document["current"] = data.profile
    customer.observations = json.dumps(document, ensure_ascii=False, separators=(",", ":"))
    db.add(customer)
    db.commit()
    audit_event(
        "customer_profile_saved",
        customer_id=operator_id,
        path=f"/api/v1/customers/operator/{target_customer_id}/profile",
        outcome="ok",
        detail=snapshot["profile_version_id"],
        extra={"target_customer_id": target_customer_id, "previous_profile_present": bool(previous)},
    )
    return {"customer_id": target_customer_id, "profile": document, "saved_version": snapshot["profile_version_id"]}


def _looks_like_mobile(value: Optional[str]) -> bool:
    if not value:
        return False
    try:
        return normalize_iran_mobile(value) is not None
    except ValueError:
        return False


def _guest_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _enforce_guest_rate_limit(request: Request) -> None:
    """IP-based limit for public POST /guest — max 10 per 60s."""
    client_ip = _guest_client_ip(request)
    now = time.time()
    window = _GUEST_RATE_WINDOW
    recent = [
        t for t in _guest_rate_limit[client_ip] if now - t < window
    ]
    if len(recent) >= _GUEST_RATE_MAX:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many guest registration requests. Try again later.",
        )
    recent.append(now)
    _guest_rate_limit[client_ip] = recent


@router.post("/", status_code=status.HTTP_201_CREATED)
async def register_customer(
    data: CustomerCreateRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    supplied_mobile = normalize_iran_mobile(data.mobile) if data.mobile else None
    token_mobile = None
    try:
        token_mobile = normalize_iran_mobile(customer_id) if customer_id and not str(customer_id).startswith("CUST_") else None
    except ValueError:
        token_mobile = None
    if supplied_mobile and token_mobile and supplied_mobile != token_mobile:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Customer identity conflict")

    facade = CustomerFacade(db)
    try:
        return _to_dict(facade.register(
            name=data.name,
            family_name=data.family_name,
            mobile=supplied_mobile or token_mobile,
        ))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="این شماره موبایل قبلاً ثبت شده است.")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.post("/guest", status_code=status.HTTP_201_CREATED)
async def register_guest(
    data: GuestCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Public guest bootstrap for Home Front Door (no JWT).

    Rate-limited by client IP (10 req / 60s). Enables:
    createGuest → pilot-token → intake without auth chicken-and-egg.
    """
    _enforce_guest_rate_limit(request)

    svc = CustomerService(db)
    try:
        kwargs: Dict[str, Any] = {}
        if data.concerns is not None:
            kwargs["concerns"] = data.concerns
        customer = svc.register_guest(name=data.name, **kwargs)
        db.commit()
        return _customer_public(customer)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/profile-facts", status_code=status.HTTP_201_CREATED)
async def create_profile_fact(
    data: ProfileFactCreateRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    from app.services.profile_fact_service import ProfileFactService

    try:
        fact = ProfileFactService(db).create(
            customer_id=customer_id,
            authorized_customer_id=customer_id,
            attribute_key=data.attribute_key,
            value=data.value,
            value_state=data.value_state,
            provenance=data.provenance,
            actor_id=customer_id,
            reason=data.reason,
        )
        result = _profile_fact_public(fact)
        db.commit()
        return result
    except ValueError as e:
        message = str(e)
        if message in {"Customer not found", "ProfileFact not found"}:
            raise HTTPException(status_code=404, detail=message)
        raise HTTPException(status_code=422, detail=message)


@router.post("/profile-facts/{fact_id}/supersede", status_code=status.HTTP_200_OK)
async def supersede_profile_fact(
    fact_id: str,
    data: ProfileFactSupersedeRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    from app.services.profile_fact_service import ProfileFactService

    try:
        fact = ProfileFactService(db).supersede(
            fact_id=fact_id,
            authorized_customer_id=customer_id,
            value=data.value,
            value_state=data.value_state,
            provenance=data.provenance,
            actor_id=customer_id,
            reason=data.reason,
        )
        result = _profile_fact_public(fact)
        db.commit()
        return result
    except ValueError as e:
        message = str(e)
        if message == "ProfileFact not found":
            raise HTTPException(status_code=404, detail=message)
        if message == "Customer ownership mismatch":
            raise HTTPException(status_code=403, detail="Access denied")
        raise HTTPException(status_code=422, detail=message)


@router.post("/profile-facts/{fact_id}/revoke", status_code=status.HTTP_200_OK)
async def revoke_profile_fact(
    fact_id: str,
    data: ProfileFactRevokeRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    from app.services.profile_fact_service import ProfileFactService

    try:
        fact = ProfileFactService(db).revoke(
            fact_id=fact_id,
            authorized_customer_id=customer_id,
            actor_id=customer_id,
            reason=data.reason,
        )
        result = _profile_fact_public(fact)
        db.commit()
        return result
    except ValueError as e:
        message = str(e)
        if message == "ProfileFact not found":
            raise HTTPException(status_code=404, detail=message)
        if message == "Customer ownership mismatch":
            raise HTTPException(status_code=403, detail="Access denied")
        raise HTTPException(status_code=422, detail=message)


@router.get("/profile-facts")
async def list_profile_facts(
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    from app.services.profile_fact_service import ProfileFactService

    try:
        facts = ProfileFactService(db).list_active(customer_id, customer_id)
        return [_to_dict(fact) for fact in facts]
    except ValueError as e:
        message = str(e)
        if message == "Customer not found":
            raise HTTPException(status_code=404, detail=message)
        if message == "Customer ownership mismatch":
            raise HTTPException(status_code=403, detail="Access denied")
        raise HTTPException(status_code=422, detail=message)


@router.post("/intake", status_code=status.HTTP_201_CREATED)
async def quick_intake(
    data: IntakeRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    """
    Intake سریع گالری.
    برمی‌گرداند: customer + recommendation_profile + (اختیاری) case
    آماده برای generate(case_id, recommendation_profile).

    Home flow: createGuest → pilot-token → intake.
    When the JWT already identifies a customer (e.g. CUST_GUEST_*), reuse that
    row instead of creating a second guest — otherwise Case belongs to B while
    token is A → generate returns 403 Access denied.
    """
    svc = CustomerService(db)
    try:
        mobile = normalize_iran_mobile(data.mobile)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    if (
        mobile
        and not data.guest
        and _looks_like_mobile(mobile)
        # Customer IDs such as CUST_GUEST_<timestamp> contain many digits,
        # but are not phone identifiers. Only compare when the whole JWT
        # subject is itself a phone-like identifier.
        and all(ch.isdigit() or ch in "+- ()" for ch in customer_id)
        and _looks_like_mobile(customer_id)
        and mobile != customer_id
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer identity conflict",
        )

    try:
        authenticated = svc.get_by_id(customer_id)
        if authenticated is not None:
            # Continue the same identity as the JWT (Home Front Door path).
            fields: Dict[str, Any] = {}
            # Preserve the legacy display-name field for established customers.
            # The new family_name field is authoritative for identity checks.
            if authenticated.customer_id.startswith("CUST_GUEST_"):
                fields["name"] = data.name
            supplied_family = data.family_name.strip() if data.family_name and data.family_name.strip() else None
            if mobile and not data.guest:
                other_customer = svc.find_by_mobile(mobile)
                if other_customer and other_customer.customer_id != authenticated.customer_id:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="این شماره موبایل قبلاً به پرونده مشتری دیگری متصل است؛ همان پرونده را بازیابی کن.")
                if not authenticated.customer_id.startswith("CUST_GUEST_"):
                    stored_mobile = normalize_iran_mobile(authenticated.mobile)
                    if stored_mobile != mobile:
                        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="شماره موبایل با شناسه مشتری فعال مطابقت ندارد.")
                    stored_family = authenticated.family_name.strip() if authenticated.family_name else None
                    if supplied_family and stored_family and stored_family.casefold() != supplied_family.casefold():
                        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="نام خانوادگی با پرونده موجود مطابقت ندارد.")
                    fields["family_name"] = supplied_family or stored_family
                elif supplied_family:
                    fields["family_name"] = supplied_family
            elif supplied_family:
                fields["family_name"] = supplied_family
            # A consultation is case-scoped input. Do not overwrite the
            # persistent customer profile here: Recommendation combines the
            # saved profile with today's consultation payload.
            if not data.open_case:
                if data.concerns is not None:
                    fields["concerns"] = data.concerns
                if data.skin_profile is not None:
                    fields["skin_profile"] = data.skin_profile
            if mobile and not data.guest:
                fields["mobile"] = mobile
            customer = svc.repository.update(authenticated.customer_id, **fields) or authenticated
        else:
            customer = svc.record_intake(
                name=data.name,
                mobile=None if data.guest else mobile,
                family_name=data.family_name,
                # When opening a Case, today's concerns/profile belong to
                # that consultation payload, not the reusable Customer record.
                concerns=data.concerns if not data.open_case else None,
                skin_profile=data.skin_profile if not data.open_case else None,
                guest=data.guest or not mobile,
            )

        # A skin profile supplied for this visit is case-scoped when a Case
        # is opened; include it in the returned recommendation profile without
        # overwriting the customer's persistent profile.
        profile_extra = {"skin_profile": data.skin_profile} if data.skin_profile is not None else None
        profile = svc.build_recommendation_profile(
            customer, concerns=data.concerns, extra=profile_extra
        )

        case_payload = None
        if data.open_case:
            case = CaseService(db).create_case(
                customer_id=customer.customer_id,
                case_type=(data.case_type or "OPEN").strip().upper(),
            )
            case_payload = {
                "case_id": case.case_id,
                "customer_id": case.customer_id,
                "case_type": case.case_type,
            }

        db.commit()
        return {
            "customer": _customer_public(customer),
            "case": case_payload,
            "recommendation_profile": profile,
            "generate_hint": {
                "path": "POST /api/v1/recommendations/generate",
                "body": {
                    "case_id": case_payload["case_id"] if case_payload else "<case_id>",
                    "customer_profile": profile,
                },
            },
        }
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="این شماره موبایل قبلاً برای پرونده دیگری ثبت شده است.")
    except ValueError as e:
        if "Customer identity conflict" in str(e) or "شماره موبایل در چند پرونده قدیمی" in str(e):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
        raise HTTPException(status_code=422, detail=str(e))


@router.get("/recommendation-profile")
async def get_recommendation_profile(
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
    concerns: Optional[str] = None,
):
    svc = CustomerService(db)
    customer = None
    if str(customer_id).startswith("CUST_"):
        customer = svc.get_by_id(customer_id)
    else:
        customer = svc.find_by_mobile(customer_id)

    profile = svc.build_recommendation_profile(customer, concerns=concerns)
    return {
        "customer_id": customer.customer_id if customer else None,
        "recommendation_profile": profile,
        "found": customer is not None,
    }


@router.get("/search")
async def search_customers_by_name_or_mobile(
    q: str = Query(..., min_length=1, description="شماره موبایل یا بخشی از نام خانوادگی مشتری"),
    db: Session = Depends(get_db),
    _auth: str = Depends(get_current_customer_id),
) -> List[Dict[str, Any]]:
    """جست‌وجوی مشتری با شماره موبایل یا نام خانوادگی؛ نام کوچک شناسه نیست."""
    svc = CustomerService(db)
    query = q.strip()
    if any(ch.isdigit() for ch in query):
        try:
            normalized = normalize_iran_mobile(query)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        found = svc.find_by_mobile(normalized)
        return [_customer_public(found)] if found else []
    found = svc.find_by_family_name(query)
    return [_customer_public(c) for c in found[:20]]


@router.get("/id/{target_customer_id}")
async def get_customer_by_id(
    target_customer_id: str,
    db: Session = Depends(get_db),
    _auth: str = Depends(get_current_customer_id),
):
    svc = CustomerService(db)
    customer = svc.get_by_id(target_customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return _customer_public(customer)


@router.get("/mobile/{mobile}")
async def find_customer_by_mobile(
    mobile: str,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    if _looks_like_mobile(customer_id) and mobile != customer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    facade = CustomerFacade(db)
    try:
        customer = facade.find_by_mobile(mobile)
    except Exception:
        customer = None

    if not customer:
        svc = CustomerService(db)
        raw = svc.find_by_mobile(mobile)
        if not raw:
            raise HTTPException(status_code=404, detail="Customer not found")
        return _customer_public(raw)

    return _to_dict(customer)


class CustomerFeedbackRequest(BaseModel):
    case_id: str
    recommendation_id: str
    outcome: Optional[str] = None
    rating: Optional[str] = None
    comment: Optional[str] = None


def _feedback_public(feedback) -> Dict[str, Any]:
    return {
        "feedback_id": feedback.feedback_id,
        "case_id": feedback.case_id,
        "recommendation_id": feedback.recommendation_id,
        "source": feedback.source,
        "outcome": feedback.outcome,
        "rating": feedback.rating,
        "comment": feedback.comment,
        "follow_up_at": feedback.follow_up_at.isoformat() if feedback.follow_up_at else None,
        "created_at": feedback.created_at.isoformat() if feedback.created_at else None,
    }


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def create_customer_feedback(
    data: CustomerFeedbackRequest,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
):
    """Record an authenticated customer's response to an existing Recommendation."""
    case = db.get(Case, data.case_id)
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    if case.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    svc = FeedbackService(db)
    try:
        feedback = svc.create_feedback(
            case_id=data.case_id,
            source="CUSTOMER",
            outcome=data.outcome,
            rating=data.rating,
            comment=data.comment,
            recommendation_id=data.recommendation_id,
        )
        db.commit()
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    audit_event(
        "customer_feedback_created",
        customer_id=customer_id,
        path="/api/v1/customers/feedback",
        outcome="ok",
        detail=feedback.feedback_id,
        extra={
            "target": {
                "case_id": feedback.case_id,
                "recommendation_id": feedback.recommendation_id,
            },
            "new_state": {
                "source": feedback.source,
                "outcome": feedback.outcome,
            },
        },
    )
    return _feedback_public(feedback)


@router.get("/feedback/case/{case_id}")
async def list_customer_feedback(
    case_id: str,
    db: Session = Depends(get_db),
    customer_id: str = Depends(get_current_customer_id),
) -> List[Dict[str, Any]]:
    """Retrieve customer responses only for a Case owned by the authenticated customer."""
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    if case.customer_id != customer_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    feedbacks = FeedbackService(db).list_by_case(case_id)
    return [_feedback_public(feedback) for feedback in feedbacks if feedback.source == "CUSTOMER"]
