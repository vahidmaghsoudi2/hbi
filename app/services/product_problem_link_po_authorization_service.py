import hashlib
import json
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.product_problem_link import ProductProblemLink
from app.models.product_problem_link_review_decision import ProductProblemLinkReviewDecision
from app.models.product_problem_link_assessment_event import ProductProblemLinkAssessmentEvent
from app.models.product_problem_link_po_authorization import ProductProblemLinkPOAuthorization
from app.models.user_role import ROLE_PO
from app.repositories.product_problem_link_repository import ProductProblemLinkRepository
from app.services.product_problem_candidate_retrieval_service import ProductProblemCandidateRetrievalService


class ProductProblemLinkPOAuthorizationService:
    """Separate PO authorization ledger; no SUPPORTED or recommendation side effects."""

    ALLOWED_DECISIONS = frozenset({
        "AUTHORIZE_PILOT_SIGNAL", "DENY_PILOT_SIGNAL", "REVOKE_PILOT_SIGNAL",
    })

    def __init__(self, db: Session):
        self.db = db
        self.repository = ProductProblemLinkRepository(db)

    @staticmethod
    def _required(value, field):
        normalized = str(value or "").strip()
        if not normalized:
            raise ValidationError(f"{field} is required.")
        return normalized

    @staticmethod
    def _fingerprint(*, link_id, decision, reason, actor_id):
        raw = json.dumps({
            "link_id": link_id, "decision": decision,
            "reason": reason, "actor_id": actor_id, "actor_role": ROLE_PO,
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def submit(self, *, link_id, decision, reason, idempotency_key, actor_id, actor_roles):
        link_id = self._required(link_id, "link_id")
        decision = self._required(decision, "decision").upper()
        reason = self._required(reason, "reason")
        idempotency_key = self._required(idempotency_key, "idempotency_key")
        actor_id = self._required(actor_id, "authenticated actor_id")

        if ROLE_PO not in set(actor_roles or ()):
            raise ValidationError("An authenticated PO role is required.")
        if decision not in self.ALLOWED_DECISIONS:
            raise ValidationError(f"Invalid PO authorization decision. Allowed: {sorted(self.ALLOWED_DECISIONS)}")
        if len(idempotency_key) < 8 or len(idempotency_key) > 128:
            raise ValidationError("idempotency_key must contain 8 to 128 characters.")

        fingerprint = self._fingerprint(
            link_id=link_id, decision=decision, reason=reason, actor_id=actor_id,
        )
        existing = self.db.query(ProductProblemLinkPOAuthorization).filter(
            ProductProblemLinkPOAuthorization.idempotency_key == idempotency_key
        ).first()
        if existing is not None:
            if existing.request_fingerprint != fingerprint:
                raise ConflictError("idempotency_key was already used with a different PO authorization request.")
            return existing

        link = self.repository.get_by_id(link_id)
        if link is None:
            raise NotFoundError(f"ProductProblemLink {link_id} not found.")
        if (link.relationship_status or "").strip().upper() != "CANDIDATE":
            raise ValidationError("PO disposition applies only to CANDIDATE assessments.")
        if self.repository.find_successor(link_id) is not None:
            raise ConflictError("Stale assessment revision; submit the PO disposition against the latest revision.")
        if link.assertion_key:
            latest = self.repository.latest_for_assertion(link.assertion_key)
            if latest is None or latest.link_id != link.link_id:
                raise ConflictError("Stale assessment revision; submit the PO disposition against the latest revision.")

        latest_disposition = self.db.query(ProductProblemLinkPOAuthorization).filter(
            ProductProblemLinkPOAuthorization.link_id == link_id
        ).order_by(
            ProductProblemLinkPOAuthorization.timestamp.desc(),
            ProductProblemLinkPOAuthorization.authorization_id.desc(),
        ).first()
        latest_decision = latest_disposition.decision if latest_disposition else None
        assessment_event = self.db.query(ProductProblemLinkAssessmentEvent).filter(
            ProductProblemLinkAssessmentEvent.link_id == link_id,
            ProductProblemLinkAssessmentEvent.event_type.in_(
                {"ASSESSMENT_CREATED", "ASSESSMENT_REVISED"}
            ),
        ).order_by(
            ProductProblemLinkAssessmentEvent.timestamp.asc(),
            ProductProblemLinkAssessmentEvent.event_id.asc(),
        ).first()
        if assessment_event is None:
            raise ValidationError(
                "Assessment creator cannot be verified from an immutable event; "
                "PO disposition remains blocked."
            )
        if assessment_event.actor_id == actor_id:
            raise ValidationError(
                "The ProductProblemLink assessment creator cannot authorize their own assessment."
            )

        review = self.db.query(ProductProblemLinkReviewDecision).filter(
            ProductProblemLinkReviewDecision.link_id == link_id
        ).first()
        if review is not None and review.actor_id == actor_id:
            raise ValidationError("PO disposition must be performed by a different actor than the assessment reviewer.")
        if decision == "REVOKE_PILOT_SIGNAL" and latest_decision != "AUTHORIZE_PILOT_SIGNAL":
            raise ValidationError("REVOKE_PILOT_SIGNAL requires a currently authorized pilot signal.")
        if decision == "DENY_PILOT_SIGNAL" and latest_decision == "AUTHORIZE_PILOT_SIGNAL":
            raise ValidationError("An active pilot authorization must be revoked, not denied.")
        if decision == "AUTHORIZE_PILOT_SIGNAL" and latest_decision == "AUTHORIZE_PILOT_SIGNAL":
            raise ConflictError("This assessment revision already has an active PO pilot authorization.")

        if decision == "AUTHORIZE_PILOT_SIGNAL":
            if review is None or review.decision != "CONFIRM_ASSESSMENT":
                raise ValidationError("A CONFIRM_ASSESSMENT reviewer decision is required before PO pilot authorization.")
            evaluated = ProductProblemCandidateRetrievalService(self.db).retrieve(
                link.problem_id, variant=(link.variant or "").strip().upper()
                if (link.variant or "").strip().upper() in {"COLOR", "NON_COLOR"} else None,
            )
            candidate = next((row for row in evaluated["candidates"] if row["link_id"] == link_id), None)
            if candidate is None:
                raise ConflictError("Assessment is not present in the current candidate projection.")
            blockers = list(candidate.get("product_gate_blockers") or [])
            blockers.extend(candidate.get("problem_gate_blockers") or [])
            if blockers:
                raise ValidationError(
                    "PO pilot authorization is blocked until all independent product and problem gates pass: "
                    + ", ".join(blockers)
                )

        try:
            row = ProductProblemLinkPOAuthorization(
                authorization_id=f"PPLPO-{uuid.uuid4().hex}",
                link_id=link.link_id,
                assertion_key=link.assertion_key,
                revision_no=link.revision_no,
                actor_id=actor_id,
                actor_role=ROLE_PO,
                decision=decision,
                reason=reason,
                idempotency_key=idempotency_key,
                request_fingerprint=fingerprint,
                correlation_id=idempotency_key,
            )
            self.db.add(row)
            self.db.flush()
            return row
        except IntegrityError as exc:
            raise ConflictError("PO authorization uniqueness or idempotency constraint was violated.") from exc

    def history(self, link_id):
        link_id = self._required(link_id, "link_id")
        if self.repository.get_by_id(link_id) is None:
            raise NotFoundError(f"ProductProblemLink {link_id} not found.")
        return self.db.query(ProductProblemLinkPOAuthorization).filter(
            ProductProblemLinkPOAuthorization.link_id == link_id
        ).order_by(
            ProductProblemLinkPOAuthorization.timestamp.asc(),
            ProductProblemLinkPOAuthorization.authorization_id.asc(),
        ).all()
