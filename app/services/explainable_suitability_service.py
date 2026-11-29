"""Read-only explainable suitability and customer consultation output projections.

A ProductProblemLink CANDIDATE is never promoted to suitability approval or a
recommendation. This module only explains current review blockers and projects
already-persisted, independently eligible recommendations.
"""
import json
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.evidence import Evidence
from app.models.inventory import Inventory
from app.models.product import Product
from app.repositories.recommendation_repository import RecommendationRepository
from app.services.product_problem_candidate_retrieval_service import (
    ProductProblemCandidateRetrievalService,
)
from app.services.skin_safety_minimum_service import SkinSafetyMinimumService


_BLOCKER_EXPLANATIONS = {
    "PRODUCT_IDENTITY_NOT_VERIFIED": "هویت محصول هنوز تأیید نشده است.",
    "PRODUCT_QA_NOT_VALID": "کنترل کیفیت محصول وضعیت معتبر ندارد.",
    "PRODUCT_NOT_ACTIVE": "چرخه عمر محصول اجازه عرضه فعال نمی‌دهد.",
    "PRODUCT_SKIN_SAFETY_MINIMUM_NOT_SATISFIED": "حداقل شواهد تأییدشده درباره موارد منع مصرف و احتیاط محصول پوستی موجود نیست.",
    "EVIDENCE_NOT_VERIFIED": "شاهد متصل به این ادعا هنوز تأیید QA نشده است.",
    "EVIDENCE_CONFLICT": "برای شاهد یا ادعای متصل تعارض ثبت شده است.",
    "VARIANT_UNKNOWN": "نسخه یا نوع محصول برای این ارتباط مشخص نیست.",
    "PROBLEM_DESCRIPTOR_ONLY": "این مورد در نقشه، توصیفگر وضعیت است و مشکل مستقل محسوب نمی‌شود.",
    "PROBLEM_BOUNDARY_OPEN": "مرز این مشکل در نقشه هنوز باز است و تا روشن‌شدن آن وارد ارزیابی تناسب نمی‌شود.",
    "PROBLEM_CLINICAL_ANCHOR_ONLY": "این مورد در نقشه، لنگر بالینی است و وارد صف تناسب مراقبت معمول نمی‌شود.",
    "PROBLEM_PARKED_EVIDENCE_BOUNDARY": "این مورد در مرز شواهد متوقف شده و برای نامزد محصول عادی مجاز نیست.",
    "PROBLEM_SAFETY_REFERRAL_ONLY": "این مورد سیگنال ایمنی/ارجاع است و نباید به نامزد مراقبت معمول تبدیل شود.",
    "PROBLEM_CONTEXT_NOT_NEED_ELIGIBLE": "این مورد زمینه/اکتشافی است و طبق نقشه، واجد شرایط Need نیست.",
    "PROBLEM_SOURCE_NOT_ACCEPTED": "وضعیت منبع این مشکل در بانک مشکلات هنوز پذیرش مستقل PO ندارد؛ ارتباط محصول وارد مرحله مجوز پایلوت نمی‌شود.",
    "RELATIONSHIP_ROLE_CONTEXT_ONLY": "نقش ارتباط، زمینه‌ای است و برای صف نامزد محصول عادی مجاز نیست.",
    "RELATIONSHIP_ROLE_CLINICAL_ANCHOR_ONLY": "نقش ارتباط، لنگر بالینی است و برای صف نامزد محصول عادی مجاز نیست.",
}


class ExplainableSuitabilityService:
    """Computed-only projection. It does not write or mutate domain records."""

    def __init__(self, db: Session):
        self.db = db
        self.candidate_retrieval = ProductProblemCandidateRetrievalService(db)
        self.recommendation_repository = RecommendationRepository(db)

    def evaluate(
        self,
        problem_id: str,
        *,
        market_region: Optional[str] = None,
        variant: Optional[str] = None,
    ) -> Dict[str, Any]:
        retrieved = self.candidate_retrieval.retrieve(
            problem_id,
            market_region=market_region,
            variant=variant,
        )
        explained = []
        for candidate in retrieved["candidates"]:
            blockers = list(candidate["product_gate_blockers"])
            problem_blockers = list(candidate.get("problem_gate_blockers") or [])
            explanations = [
                _BLOCKER_EXPLANATIONS.get(code, code)
                for code in blockers
            ]
            if problem_blockers:
                blockers.extend(problem_blockers)
                explanations.extend(
                    _BLOCKER_EXPLANATIONS.get(code, code)
                    for code in problem_blockers
                )
            if blockers:
                suitability_status = "BLOCKED"
            else:
                suitability_status = "HUMAN_REVIEW_REQUIRED"
                explanations.append(
                    "ارتباط فقط در وضعیت CANDIDATE است؛ ارزیابی انسانی لازم است و این مورد تأیید تناسب یا توصیه محصول نیست."
                )
            explained.append({
                **candidate,
                "suitability_status": suitability_status,
                "explanations": explanations,
                "recommendation_eligible": False,
            })

        return {
            "problem_id": retrieved["problem_id"],
            "problem_map_version": retrieved["problem_map_version"],
            "evaluation_mode": "EXPLAINABLE_HUMAN_REVIEW_ONLY",
            "market_scope_mode": retrieved["market_scope_mode"],
            "market_filter_applied": retrieved["market_filter_applied"],
            "requested_market_region": retrieved["requested_market_region"],
            "computed_only": True,
            "recommendation_eligible": False,
            "candidate_count": retrieved["candidate_count"],
            "excluded_integrity_count": retrieved["excluded_integrity_count"],
            "candidates": explained,
            "empty_result_reason": (
                "NO_CURRENT_PRODUCT_PROBLEM_CANDIDATES"
                if not explained else None
            ),
        }

    @staticmethod
    def _read_json_list(value: Optional[str]) -> list:
        if not value:
            return []
        try:
            decoded = json.loads(value)
        except (TypeError, ValueError):
            return []
        return decoded if isinstance(decoded, list) else []

    def _has_current_referenced_support(self, row, evidences) -> bool:
        """Require the recommendation's own original supporting Evidence to remain valid."""
        refs = self._read_json_list(getattr(row, "evidence_refs", None))
        if not refs:
            return False

        by_id = {ev.evidence_id: ev for ev in evidences}
        by_claim_id = {
            ev.claim_id: ev for ev in evidences if getattr(ev, "claim_id", None)
        }
        has_referenced_support = False

        for raw_ref in refs:
            if isinstance(raw_ref, str):
                ref_id = raw_ref
                snapshot = {}
            elif isinstance(raw_ref, dict):
                ref_id = raw_ref.get("evidence_id") or raw_ref.get("claim_id")
                snapshot = raw_ref
            else:
                return False

            if not ref_id:
                return False
            evidence = by_id.get(ref_id) or by_claim_id.get(ref_id)
            if evidence is None:
                return False

            original_qa = (snapshot.get("qa_status") or "").strip().upper()
            original_conflict = (
                (snapshot.get("conflict_status") or "").strip().upper() == "CONFLICT"
                or (snapshot.get("claim_type") or "").strip().upper() == "CONFLICT"
            )
            was_supporting = (
                original_qa in {"APPROVED", "VERIFIED"} and not original_conflict
            ) if original_qa else (
                (evidence.qa_status or "").strip().upper() in {"APPROVED", "VERIFIED"}
                and (evidence.conflict_status or "").strip().upper() != "CONFLICT"
                and (evidence.claim_type or "").strip().upper() != "CONFLICT"
            )

            if not was_supporting:
                continue

            current_qa = (evidence.qa_status or "").strip().upper()
            current_conflict = (
                (evidence.conflict_status or "").strip().upper() == "CONFLICT"
                or (evidence.claim_type or "").strip().upper() == "CONFLICT"
            )
            if current_qa not in {"APPROVED", "VERIFIED"} or current_conflict:
                return False
            has_referenced_support = True

        return has_referenced_support

    def _is_currently_eligible(
        self, row, product: Optional[Product], *, case_type: Optional[str] = None
    ) -> bool:
        """Recheck mutable product, stock, and evidence gates at read time.

        Recommendation.eligibility_status is an evaluation snapshot. It must not
        outlive a later product deactivation, stock-out, or evidence conflict.
        This projection stays read-only and never upgrades a stored row.
        """
        if product is None:
            return False
        if (
            (case_type or "").strip().upper() == "SKIN"
            and (product.product_line or "").strip().upper() == "SKIN"
        ):
            if not SkinSafetyMinimumService(self.db).evaluate(
                product.product_id
            ).satisfied:
                return False
        if (product.identity_status or "").strip().upper() != "VERIFIED":
            return False
        if (product.qa_verdict or "").strip().upper() != "VALID":
            return False
        if (product.status or "").strip().upper() != "ACTIVE":
            return False

        inventory = (
            self.db.query(Inventory)
            .filter(Inventory.product_id == product.product_id)
            .first()
        )
        if inventory is None:
            return False
        if (inventory.stock_status or "").strip().upper() == "OUT_OF_STOCK":
            return False
        available = inventory.quantity_available or 0
        reserved = inventory.quantity_reserved or 0
        if available - reserved <= 0:
            return False

        evidences = (
            self.db.query(Evidence)
            .filter(Evidence.product_id == product.product_id)
            .all()
        )
        # RecommendationService treats every unresolved conflict as a hard
        # review gate, regardless of market provenance.
        if any(
            (ev.conflict_status or "").strip().upper() == "CONFLICT"
            or (ev.claim_type or "").strip().upper() == "CONFLICT"
            for ev in evidences
        ):
            return False
        has_current_referenced_support = self._has_current_referenced_support(
            row, evidences
        )
        return has_current_referenced_support and (row.evidence_score or 0.0) > 0.0

    def consultation_output(self, case_id: str) -> Dict[str, Any]:
        """Return the visit context and only already-eligible persisted recommendations."""
        case = self.db.get(Case, case_id)
        if case is None:
            raise LookupError(f"Case {case_id} not found.")

        envelope: Dict[str, Any] = {}
        try:
            decoded = json.loads(case.evidence_gaps or "{}")
            if isinstance(decoded, dict):
                envelope = decoded
        except (TypeError, ValueError):
            pass
        consultation_context = envelope.get("consultation_v1")
        if not isinstance(consultation_context, dict):
            consultation_context = None

        eligible_rows = [
            row for row in self.recommendation_repository.find_by_case(case_id)
            if (row.eligibility_status or "").strip().upper() == "ELIGIBLE"
        ]
        eligible_rows.sort(
            key=lambda row: (row.ranking_score or 0.0, row.recommendation_id),
            reverse=True,
        )
        recommendations = []
        excluded_stale_recommendation_count = 0
        for row in eligible_rows:
            product = self.db.get(Product, row.product_id)
            if not self._is_currently_eligible(
                row, product, case_type=case.case_type
            ):
                excluded_stale_recommendation_count += 1
                continue
            recommendations.append({
                "recommendation_id": row.recommendation_id,
                "product_id": row.product_id,
                "brand": product.brand if product else None,
                "product_name": product.product_name if product else None,
                "eligibility_status": "ELIGIBLE",
                "need_match_score": row.need_match_score,
                "evidence_score": row.evidence_score,
                "ranking_score": row.ranking_score,
                "warnings": self._read_json_list(row.warnings),
            })

        return {
            "case_id": case.case_id,
            "case_type": case.case_type,
            "consultation_context": consultation_context,
            "consultation_context_status": (
                "PRESENT" if consultation_context is not None else "NOT_RECORDED"
            ),
            "recommendation_status": (
                "RECOMMENDATIONS_AVAILABLE"
                if recommendations else "NO_ELIGIBLE_RECOMMENDATION"
            ),
            "recommendation_count": len(recommendations),
            "excluded_stale_recommendation_count": excluded_stale_recommendation_count,
            "recommendations": recommendations,
            "generated_from": "PERSISTED_CASE_AND_RECOMMENDATION_RECORDS",
            "computed_only": True,
        }
