from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.audit import audit_event
from app.core.authorization import require_any_role
from app.core.deps import get_db
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.interface.product_problem_link_schemas import (
    ProductProblemLinkCreate,
    ProductProblemLinkReassess,
    ProductProblemLinkResponse,
    ProductProblemCandidateRetrievalResponse,
)
from app.interface.product_problem_link_po_authorization_schemas import (
    ProductProblemLinkPOAuthorizationSubmit, ProductProblemLinkPOAuthorizationResponse,
)
from app.services.product_problem_link_po_authorization_service import ProductProblemLinkPOAuthorizationService
from app.interface.product_problem_link_review_schemas import (
    ProductProblemLinkReviewSubmit, ProductProblemLinkReviewResponse,
)
from app.services.product_problem_link_review_service import ProductProblemLinkReviewService
from app.models.user_role import ROLE_ADMIN, ROLE_PO, ROLE_REVIEWER_QA, ROLE_EDITOR
from app.interface.problem_need_mapping_schemas import (
    ProblemNeedMappingCreate, ProblemNeedMappingDecisionSubmit,
    ProblemNeedMappingResponse, ProblemNeedMappingDecisionResponse,
)
from app.services.problem_need_mapping_service import ProblemNeedMappingService
from app.models.user_role import ROLE_EDITOR
from app.services.product_problem_link_service import ProductProblemLinkService
from app.services.product_problem_candidate_retrieval_service import ProductProblemCandidateRetrievalService

router = APIRouter()


def _raise_http_domain_error(exc: Exception) -> None:
    if isinstance(exc, NotFoundError):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    if isinstance(exc, ValidationError):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    if isinstance(exc, ConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    raise exc


@router.post("/", response_model=ProductProblemLinkResponse, status_code=status.HTTP_201_CREATED)
async def create_product_problem_link(
    payload: ProductProblemLinkCreate,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_PO, ROLE_ADMIN)),
):
    subject_id, roles = auth
    data = payload.model_dump()
    reason = data.pop("reason")
    try:
        record = ProductProblemLinkService(db).create_link(
            **data, reason=reason, actor_id=subject_id, actor_role=sorted(roles)[0]
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "product_problem_link_create",
            customer_id=subject_id,
            path="/api/v1/product-problem-links/",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles)},
        )
        _raise_http_domain_error(exc)

    audit_event(
        "product_problem_link_create",
        customer_id=subject_id,
        path="/api/v1/product-problem-links/",
        outcome="ok",
        detail=record.link_id,
        extra={
            "actor_role": sorted(roles),
            "product_id": record.product_id,
            "problem_id": record.problem_id,
            "relationship_status": record.relationship_status,
        },
    )
    return ProductProblemLinkResponse.model_validate(record)


@router.post("/{link_id}/reassess", response_model=ProductProblemLinkResponse, status_code=status.HTTP_201_CREATED)
async def reassess_product_problem_link(
    link_id: str,
    payload: ProductProblemLinkReassess,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_PO, ROLE_ADMIN)),
):
    subject_id, roles = auth
    data = payload.model_dump()
    expected_revision_no = data.pop("expected_revision_no")
    reason = data.pop("reason")
    try:
        record = ProductProblemLinkService(db).reassess_link(
            link_id, expected_revision_no=expected_revision_no,
            **data, reason=reason, actor_id=subject_id, actor_role=sorted(roles)[0]
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "product_problem_link_reassess",
            customer_id=subject_id,
            path=f"/api/v1/product-problem-links/{link_id}/reassess",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles), "link_id": link_id},
        )
        _raise_http_domain_error(exc)

    audit_event(
        "product_problem_link_reassess",
        customer_id=subject_id,
        path=f"/api/v1/product-problem-links/{link_id}/reassess",
        outcome="ok",
        detail=record.link_id,
        extra={
            "actor_role": sorted(roles),
            "product_id": record.product_id,
            "problem_id": record.problem_id,
            "relationship_status": record.relationship_status,
            "supersedes_link_id": record.supersedes_link_id,
            "revision_no": record.revision_no,
        },
    )
    return ProductProblemLinkResponse.model_validate(record)




@router.get(
    "/candidates",
    response_model=ProductProblemCandidateRetrievalResponse,
)
async def retrieve_product_problem_candidates(
    problem_id: str = Query(..., min_length=3, max_length=3, pattern=r"^P\d{2}$"),
    market_region: Optional[str] = Query(default=None, min_length=2, max_length=64),
    variant: Optional[str] = Query(default=None, min_length=1, max_length=16, pattern=r"^(COLOR|NON_COLOR)$"),
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    """Read current CANDIDATE links for controlled human review only."""
    try:
        result = ProductProblemCandidateRetrievalService(db).retrieve(
            problem_id,
            market_region=market_region,
            variant=variant,
        )
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return result


@router.get("/{link_id}/history")
async def get_product_problem_link_history(
    link_id: str,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    try:
        result = ProductProblemLinkService(db).history(link_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return {
        "assessments": [ProductProblemLinkResponse.model_validate(row).model_dump(mode="json") for row in result["assessments"]],
        "events": [
            {
                "event_id": row.event_id, "link_id": row.link_id,
                "revision_no": row.revision_no, "actor_id": row.actor_id,
                "actor_role": row.actor_role, "event_type": row.event_type,
                "reason": row.reason, "before_state": row.before_state,
                "after_state": row.after_state, "correlation_id": row.correlation_id,
                "timestamp": row.timestamp.isoformat() if row.timestamp else None,
            } for row in result["events"]
        ],
    }


@router.get("/", response_model=List[ProductProblemLinkResponse])
async def list_product_problem_links(
    product_id: Optional[str] = Query(default=None, min_length=1, max_length=128),
    problem_id: Optional[str] = Query(default=None, min_length=3, max_length=3, pattern=r"^P\d{2}$"),
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    if bool(product_id) == bool(problem_id):
        raise HTTPException(status_code=422, detail="Provide exactly one of product_id or problem_id.")
    service = ProductProblemLinkService(db)
    try:
        records = service.list_by_product(product_id) if product_id is not None else service.list_by_problem(problem_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return [ProductProblemLinkResponse.model_validate(row) for row in records]



@router.post(
    "/{link_id}/review",
    response_model=ProductProblemLinkReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_product_problem_link_review(
    link_id: str,
    payload: ProductProblemLinkReviewSubmit,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_ADMIN)),
):
    """Append one immutable human review decision for the exact current assessment revision."""
    subject_id, roles = auth
    try:
        record = ProductProblemLinkReviewService(db).submit(
            link_id=link_id,
            decision=payload.decision,
            reason=payload.reason,
            idempotency_key=payload.idempotency_key,
            actor_id=subject_id,
            actor_roles=roles,
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "product_problem_link_review",
            customer_id=subject_id,
            path=f"/api/v1/product-problem-links/{link_id}/review",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles), "link_id": link_id},
        )
        _raise_http_domain_error(exc)

    audit_event(
        "product_problem_link_review",
        customer_id=subject_id,
        path=f"/api/v1/product-problem-links/{link_id}/review",
        outcome="ok",
        detail=record.decision_id,
        extra={
            "actor_role": record.actor_role,
            "link_id": record.link_id,
            "revision_no": record.revision_no,
            "decision": record.decision,
        },
    )
    return ProductProblemLinkReviewResponse.model_validate(record)


@router.post(
    "/{link_id}/po-authorization",
    response_model=ProductProblemLinkPOAuthorizationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_product_problem_link_po_authorization(
    link_id: str,
    payload: ProductProblemLinkPOAuthorizationSubmit,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_PO)),
):
    """Append a separate PO disposition; it never sets SUPPORTED or enables recommendations."""
    subject_id, roles = auth
    try:
        record = ProductProblemLinkPOAuthorizationService(db).submit(
            link_id=link_id,
            decision=payload.decision,
            reason=payload.reason,
            idempotency_key=payload.idempotency_key,
            actor_id=subject_id,
            actor_roles=roles,
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "product_problem_link_po_authorization",
            customer_id=subject_id,
            path=f"/api/v1/product-problem-links/{link_id}/po-authorization",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles), "link_id": link_id},
        )
        _raise_http_domain_error(exc)

    audit_event(
        "product_problem_link_po_authorization",
        customer_id=subject_id,
        path=f"/api/v1/product-problem-links/{link_id}/po-authorization",
        outcome="ok",
        detail=record.authorization_id,
        extra={
            "actor_role": record.actor_role,
            "link_id": record.link_id,
            "revision_no": record.revision_no,
            "decision": record.decision,
        },
    )
    return ProductProblemLinkPOAuthorizationResponse.model_validate(record)


@router.get(
    "/{link_id}/po-authorization-history",
    response_model=List[ProductProblemLinkPOAuthorizationResponse],
)
async def get_product_problem_link_po_authorization_history(
    link_id: str,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    try:
        records = ProductProblemLinkPOAuthorizationService(db).history(link_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return [ProductProblemLinkPOAuthorizationResponse.model_validate(row) for row in records]


@router.get(
    "/{link_id}/review-history",
    response_model=List[ProductProblemLinkReviewResponse],
)
async def get_product_problem_link_review_history(
    link_id: str,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    try:
        records = ProductProblemLinkReviewService(db).history(link_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return [ProductProblemLinkReviewResponse.model_validate(row) for row in records]


@router.post(
    "/problem-need-mappings/",
    response_model=ProblemNeedMappingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_problem_need_mapping(
    payload: ProblemNeedMappingCreate,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_EDITOR, ROLE_PO, ROLE_ADMIN)),
):
    """Create an immutable mapping proposal; no Need or recommendation is approved."""
    subject_id, roles = auth
    try:
        projection = ProblemNeedMappingService(db).create(
            **payload.model_dump(), actor_id=subject_id, actor_roles=roles,
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "problem_need_mapping_create",
            customer_id=subject_id,
            path="/api/v1/product-problem-links/problem-need-mappings/",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles)},
        )
        _raise_http_domain_error(exc)
    audit_event(
        "problem_need_mapping_create",
        customer_id=subject_id,
        path="/api/v1/product-problem-links/problem-need-mappings/",
        outcome="ok",
        detail=projection["mapping_id"],
        extra={
            "actor_role": sorted(roles),
            "problem_id": projection["problem_id"],
            "canonical_need_id": projection["canonical_need_id"],
            "mapping_version": projection["mapping_version"],
        },
    )
    return ProblemNeedMappingResponse.model_validate(projection)


@router.get(
    "/problem-need-mappings/",
    response_model=List[ProblemNeedMappingResponse],
)
async def list_problem_need_mappings(
    problem_id: Optional[str] = Query(default=None, min_length=3, max_length=3, pattern=r"^P\d{2}$"),
    canonical_need_id: Optional[str] = Query(default=None, min_length=1, max_length=64),
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN, ROLE_EDITOR)),
):
    if not problem_id and not canonical_need_id:
        raise HTTPException(status_code=422, detail="Provide problem_id or canonical_need_id.")
    rows = ProblemNeedMappingService(db).list(
        problem_id=problem_id, canonical_need_id=canonical_need_id,
    )
    return [ProblemNeedMappingResponse.model_validate(row) for row in rows]


@router.get(
    "/problem-need-mappings/{mapping_id}",
    response_model=ProblemNeedMappingResponse,
)
async def get_problem_need_mapping(
    mapping_id: str,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN, ROLE_EDITOR)),
):
    try:
        result = ProblemNeedMappingService(db).get(mapping_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return ProblemNeedMappingResponse.model_validate(result)


@router.post(
    "/problem-need-mappings/{mapping_id}/decisions",
    response_model=ProblemNeedMappingDecisionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def decide_problem_need_mapping(
    mapping_id: str,
    payload: ProblemNeedMappingDecisionSubmit,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN)),
):
    subject_id, roles = auth
    try:
        record = ProblemNeedMappingService(db).decide(
            mapping_id=mapping_id,
            **payload.model_dump(),
            actor_id=subject_id,
            actor_roles=roles,
        )
        db.commit()
    except (NotFoundError, ValidationError, ConflictError) as exc:
        db.rollback()
        audit_event(
            "problem_need_mapping_decision",
            customer_id=subject_id,
            path=f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
            outcome="denied",
            detail=str(exc),
            extra={"actor_role": sorted(roles), "mapping_id": mapping_id},
        )
        _raise_http_domain_error(exc)
    audit_event(
        "problem_need_mapping_decision",
        customer_id=subject_id,
        path=f"/api/v1/product-problem-links/problem-need-mappings/{mapping_id}/decisions",
        outcome="ok",
        detail=record.decision_id,
        extra={
            "actor_role": record.actor_role,
            "mapping_id": record.mapping_id,
            "mapping_version": record.mapping_version,
            "decision": record.decision,
        },
    )
    return ProblemNeedMappingDecisionResponse.model_validate(record)


@router.get(
    "/problem-need-mappings/{mapping_id}/history",
)
async def get_problem_need_mapping_history(
    mapping_id: str,
    db: Session = Depends(get_db),
    auth=Depends(require_any_role(ROLE_REVIEWER_QA, ROLE_PO, ROLE_ADMIN, ROLE_EDITOR)),
):
    try:
        result = ProblemNeedMappingService(db).history(mapping_id)
    except (NotFoundError, ValidationError, ConflictError) as exc:
        _raise_http_domain_error(exc)
    return {
        "mappings": [ProblemNeedMappingResponse.model_validate(row).model_dump(mode="json") for row in result["mappings"]],
        "decisions": [ProblemNeedMappingDecisionResponse.model_validate(row).model_dump(mode="json") for row in result["decisions"]],
    }
