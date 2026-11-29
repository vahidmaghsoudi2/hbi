import hashlib
import json
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.product_problem_link import ProductProblemLink
from app.models.product_problem_link_review_decision import ProductProblemLinkReviewDecision
from app.models.product_problem_link_assessment_event import ProductProblemLinkAssessmentEvent
from app.repositories.product_problem_link_repository import ProductProblemLinkRepository


class ProductProblemLinkReviewService:
    """Append-only human review decisions; no approval or recommendation side effects."""

    ALLOWED_DECISIONS = frozenset({
        "CONFIRM_ASSESSMENT", "REQUEST_REVISION",
        "REJECT_ASSESSMENT", "DEFER_ASSESSMENT",
    })
    ALLOWED_REVIEW_ROLES = frozenset({"Reviewer/QA", "Admin"})

    def __init__(self, db: Session):
        self.db = db
        self.repository = ProductProblemLinkRepository(db)

    @staticmethod
    def _required(value, field):
        normalized = str(value or "").strip()
        if not normalized:
            raise ValidationError(f"{field} is required.")
        return normalized

    def _fingerprint(self, *, link_id, decision, reason, actor_id, actor_role):
        raw = json.dumps({
            "link_id": link_id, "decision": decision, "reason": reason,
            "actor_id": actor_id, "actor_role": actor_role,
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def submit(self, *, link_id, decision, reason, idempotency_key,
               actor_id, actor_roles):
        link_id = self._required(link_id, "link_id")
        decision = self._required(decision, "decision").upper()
        reason = self._required(reason, "reason")
        idempotency_key = self._required(idempotency_key, "idempotency_key")
        actor_id = self._required(actor_id, "authenticated actor_id")
        roles = set(actor_roles or ())
        allowed = roles.intersection(self.ALLOWED_REVIEW_ROLES)
        if not allowed:
            raise ValidationError("A Reviewer/QA or Admin role is required.")
        actor_role = "Reviewer/QA" if "Reviewer/QA" in allowed else "Admin"
        if decision not in self.ALLOWED_DECISIONS:
            raise ValidationError(f"Invalid review decision. Allowed: {sorted(self.ALLOWED_DECISIONS)}")
        if len(idempotency_key) < 8 or len(idempotency_key) > 128:
            raise ValidationError("idempotency_key must contain 8 to 128 characters.")

        fingerprint = self._fingerprint(
            link_id=link_id, decision=decision, reason=reason,
            actor_id=actor_id, actor_role=actor_role,
        )
        existing = self.db.query(ProductProblemLinkReviewDecision).filter(
            ProductProblemLinkReviewDecision.idempotency_key == idempotency_key
        ).first()
        if existing is not None:
            if existing.request_fingerprint != fingerprint:
                raise ConflictError("idempotency_key was already used with a different review request.")
            return existing

        link = self.repository.get_by_id(link_id)
        if link is None:
            raise NotFoundError(f"ProductProblemLink {link_id} not found.")
        if (link.relationship_status or "").strip().upper() != "CANDIDATE":
            raise ValidationError("Only CANDIDATE assessments can enter the human review queue.")
        if self.repository.find_successor(link_id) is not None:
            raise ConflictError("Stale assessment revision; review the latest successor revision.")
        if link.assertion_key:
            latest = self.repository.latest_for_assertion(link.assertion_key)
            if latest is None or latest.link_id != link.link_id:
                raise ConflictError("Stale assessment revision; review the latest revision.")

        # The immutable assessment event is the authoritative creator/reviser
        # identity for this exact revision. Fail closed for legacy rows without
        # a corresponding event, and prohibit self-review by the submitter.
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
                "reassess through the audited workflow before human review."
            )
        if assessment_event.actor_id == actor_id:
            raise ValidationError(
                "The ProductProblemLink assessment creator cannot review their own assessment."
            )

        duplicate = self.db.query(ProductProblemLinkReviewDecision).filter(
            ProductProblemLinkReviewDecision.link_id == link_id
        ).first()
        if duplicate is not None:
            raise ConflictError("A review decision already exists for this exact assessment revision.")

        try:
            row = ProductProblemLinkReviewDecision(
                decision_id=f"PPLRD-{uuid.uuid4().hex}",
                link_id=link.link_id,
                assertion_key=link.assertion_key,
                revision_no=link.revision_no,
                actor_id=actor_id,
                actor_role=actor_role,
                decision=decision,
                reason=reason,
                before_state=json.dumps({
                    "review_status": "PENDING", "link_id": link.link_id,
                    "revision_no": link.revision_no,
                }, sort_keys=True, ensure_ascii=False),
                after_state=json.dumps({
                    "review_status": decision, "decision": decision,
                    "reason": reason, "actor_id": actor_id, "actor_role": actor_role,
                    "link_id": link.link_id, "revision_no": link.revision_no,
                }, sort_keys=True, ensure_ascii=False),
                idempotency_key=idempotency_key,
                request_fingerprint=fingerprint,
                correlation_id=idempotency_key,
            )
            self.db.add(row)
            self.db.flush()
            return row
        except IntegrityError as exc:
            raise ConflictError("Review decision uniqueness or idempotency constraint was violated.") from exc

    def history(self, link_id):
        link_id = self._required(link_id, "link_id")
        if self.repository.get_by_id(link_id) is None:
            raise NotFoundError(f"ProductProblemLink {link_id} not found.")
        return self.db.query(ProductProblemLinkReviewDecision).filter(
            ProductProblemLinkReviewDecision.link_id == link_id
        ).order_by(ProductProblemLinkReviewDecision.timestamp.asc()).all()
