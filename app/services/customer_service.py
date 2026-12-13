from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.services.base import BaseService
from datetime import datetime
import uuid



_PERSIAN_DIGIT_TRANSLATION = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)


def normalize_iran_mobile(value: Optional[str]) -> Optional[str]:
    """Normalize a supplied Iranian mobile to exactly 11 ASCII digits."""
    if value is None or not str(value).strip():
        return None
    normalized = str(value).translate(_PERSIAN_DIGIT_TRANSLATION).strip()
    for separator in (" ", "-", "(", ")", "\t", "\n"):
        normalized = normalized.replace(separator, "")
    if not normalized.isdigit() or len(normalized) != 11 or not normalized.startswith("09"):
        raise ValueError("شماره موبایل باید دقیقاً ۱۱ رقم و با ۰۹ شروع شود.")
    return normalized


def _new_customer_id(prefix: str = "CUST") -> str:
    """شناسه یکتا حتی در ثبت‌های هم‌ثانیه (تست و گالری شلوغ)."""
    return f"{prefix}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{uuid.uuid4().hex[:6]}"


class CustomerService(BaseService[Customer, CustomerRepository]):
    def __init__(self, db: Session):
        super().__init__(CustomerRepository(db), db)

    def find_by_mobile(self, mobile: str) -> Optional[Customer]:
        normalized = normalize_iran_mobile(mobile)
        if not normalized:
            return None
        matches = []
        for candidate in self.repository.db.query(Customer).all():
            try:
                candidate_mobile = normalize_iran_mobile(candidate.mobile)
            except ValueError:
                continue
            if candidate_mobile == normalized:
                matches.append(candidate)
        if len(matches) > 1:
            raise ValueError("شماره موبایل در چند پرونده قدیمی تکرار شده است؛ ابتدا باید موارد تکراری بررسی شوند.")
        return matches[0] if matches else None

    def find_by_name(self, name: str) -> List[Customer]:
        return self.repository.find_by_name(name)

    def find_by_family_name(self, family_name: str) -> List[Customer]:
        return self.repository.find_by_family_name(family_name)

    def get_with_cases(self, customer_id: str) -> Optional[Customer]:
        return self.repository.get_with_cases(customer_id)

    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        return self.repository.get_by_id(customer_id)

    def register_customer(self, name: str, mobile: Optional[str] = None, family_name: Optional[str] = None, **kwargs) -> Customer:
        normalized_mobile = normalize_iran_mobile(mobile)
        if normalized_mobile:
            existing = self.find_by_mobile(normalized_mobile)
            if existing:
                raise ValueError("این شماره موبایل قبلاً برای مشتری دیگری ثبت شده است.")
        # Legacy consent columns remain for backward compatibility only.
        # They are not a condition for creating, reading, or saving a profile.
        kwargs.pop("consent_to_store_data", None)
        kwargs.pop("consent_date", None)
        return self.create(
            customer_id=_new_customer_id("CUST"),
            name=name.strip(),
            family_name=family_name.strip() if family_name and family_name.strip() else None,
            mobile=normalized_mobile,
            **kwargs,
        )

    def register_guest(self, name: str = "مهمان", **kwargs) -> Customer:
        """Create a stable customer record when no mobile is supplied."""
        kwargs.pop("mobile", None)
        kwargs.pop("consent_to_store_data", None)
        kwargs.pop("consent_date", None)
        return self.create(
            customer_id=_new_customer_id("CUST_GUEST"),
            name=(name or "مهمان").strip(),
            mobile=None,
            **kwargs,
        )

    def record_intake(
        self,
        *,
        name: str,
        mobile: Optional[str] = None,
        family_name: Optional[str] = None,
        concerns: Optional[str] = None,
        consent: int = 0,
        skin_profile: Optional[str] = None,
        guest: bool = False,
    ) -> Customer:
        """ثبت سریع گالری: نام + موبایل/مهمان + نگرانی امروز + رضایت."""
        # The legacy consent argument is accepted but ignored.
        fields: Dict[str, Any] = {}
        if concerns is not None:
            fields["concerns"] = concerns
        if skin_profile is not None:
            fields["skin_profile"] = skin_profile

        normalized_mobile = normalize_iran_mobile(mobile)
        if guest or not normalized_mobile:
            return self.register_guest(name=name, **fields)

        existing = self.find_by_mobile(normalized_mobile)
        normalized_family = family_name.strip() if family_name and family_name.strip() else None
        if existing:
            # A mobile number alone never transfers or confirms identity.
            if not normalized_family or not existing.family_name or existing.family_name.casefold() != normalized_family.casefold():
                raise ValueError("Customer identity conflict: mobile and family_name must both match")
            return self.repository.update(existing.customer_id, **fields)

        return self.register_customer(name=name, mobile=normalized_mobile, family_name=normalized_family, **fields)

    def build_recommendation_profile(
        self,
        customer: Optional[Customer] = None,
        *,
        concerns: Optional[Any] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """customer_profile برای RecommendationFacade.generate — قرارداد Qwen1."""
        profile: Dict[str, Any] = {}
        if customer is not None:
            if customer.skin_profile:
                profile["skin_profile"] = customer.skin_profile
            if customer.hair_profile:
                profile["hair_profile"] = customer.hair_profile
            if customer.scalp_profile:
                profile["scalp_profile"] = customer.scalp_profile
            if customer.age_range:
                profile["age_range"] = customer.age_range
            stored = customer.concerns
        else:
            stored = None

        if concerns is not None and concerns != "":
            profile["concerns"] = concerns
        elif stored:
            profile["concerns"] = stored
        else:
            profile["concerns"] = ""

        if extra:
            profile.update(extra)
        return profile
