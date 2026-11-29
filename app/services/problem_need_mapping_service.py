import hashlib
import json
import re
import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.domain.skin_problem_candidate_policy import candidate_blocker
from app.models.problem_need_mapping import ProblemNeedMapping
from app.models.problem_need_mapping_decision import ProblemNeedMappingDecision
from app.models.user_role import ROLE_ADMIN, ROLE_EDITOR, ROLE_PO, ROLE_REVIEWER_QA
from app.services.need_normalization import CANONICAL_NEEDS


class ProblemNeedMappingService:
    """Versioned Problem→Need proposals; acceptance never activates Recommendation use."""

    PROBLEM_MAP_VERSION = "SKIN_PROBLEM_SPACE_MAP_V0.1"
    # Empty by design: no P-code currently has a completed, independently
    # reviewed evidence packet in the active Problem Bank evidence queue.
    # Add a code only through a reviewed code change backed by the packet.
    # Exact packet references, not a bare P-code allowlist. A future packet
    # must be independently reviewed and registered by exact immutable ID/hash.
    EVIDENCE_PACKET_READY_REFERENCES = {}
    # Separate source-level PO acceptance gate. A mapping cannot be PO-accepted
    # while its underlying Problem Bank item remains unaccepted/unresolved.
    PO_ACCEPTANCE_READY_PROBLEM_IDS = frozenset()
    REVIEW_DECISIONS = frozenset({
        "CONFIRM_MAPPING", "REQUEST_REVISION", "REJECT_MAPPING", "DEFER_MAPPING",
    })
    PO_DECISIONS = frozenset({
        "ACCEPT_MAPPING", "PO_REJECT_MAPPING", "PO_DEFER_MAPPING", "REVOKE_MAPPING",
    })
    STATUS = {
        "CONFIRM_MAPPING": "REVIEW_CONFIRMED",
        "REQUEST_REVISION": "REVISION_REQUIRED",
        "REJECT_MAPPING": "REVIEW_REJECTED",
        "DEFER_MAPPING": "DEFERRED",
        "ACCEPT_MAPPING": "PO_ACCEPTED",
        "PO_REJECT_MAPPING": "PO_REJECTED",
        "PO_DEFER_MAPPING": "PO_DEFERRED",
        "REVOKE_MAPPING": "PO_REVOKED",
    }

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _required(value, field):
        result = str(value or "").strip()
        if not result:
            raise ValidationError(f"{field} is required.")
        return result

    @staticmethod
    def _fingerprint(payload):
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _latest_mapping(self, mapping_key):
        return self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.mapping_key == mapping_key
        ).order_by(ProblemNeedMapping.mapping_version.desc()).first()

    def _latest_decision(self, mapping_id):
        return self.db.query(ProblemNeedMappingDecision).filter(
            ProblemNeedMappingDecision.mapping_id == mapping_id
        ).order_by(
            ProblemNeedMappingDecision.timestamp.desc(),
            ProblemNeedMappingDecision.decision_id.desc(),
        ).first()

    def _assert_current(self, mapping):
        latest = self._latest_mapping(mapping.mapping_key)
        if latest is None or latest.mapping_id != mapping.mapping_id:
            raise ConflictError("Stale mapping revision; submit the decision against the latest mapping version.")

    def _latest_review_decision(self, mapping_id):
        return self.db.query(ProblemNeedMappingDecision).filter(
            ProblemNeedMappingDecision.mapping_id == mapping_id,
            ProblemNeedMappingDecision.decision.in_(self.REVIEW_DECISIONS),
        ).order_by(
            ProblemNeedMappingDecision.timestamp.desc(),
            ProblemNeedMappingDecision.decision_id.desc(),
        ).first()

    def create(self, *, problem_id, problem_definition_ref, canonical_need_id,
               source_problem_map_version, owner, rationale, evidence_reference,
               idempotency_key, actor_id, actor_roles):
        actor_id = self._required(actor_id, "authenticated actor_id")
        roles = set(actor_roles or ())
        if not roles.intersection({ROLE_EDITOR, ROLE_PO, ROLE_ADMIN}):
            raise ValidationError("Editor, PO, or Admin role is required to propose a mapping.")

        problem_id = self._required(problem_id, "problem_id").upper()
        if not re.fullmatch(r"P\d{2}", problem_id) or not 1 <= int(problem_id[1:]) <= 61:
            raise ValidationError("problem_id must reference P01-P61.")
        if problem_id in {"P04", "P22", "P51"}:
            raise ValidationError(f"{problem_id} is a descriptor/context-only item and cannot be mapped to a Need.")
        blocker = candidate_blocker(problem_id, "presentation")
        if blocker:
            raise ValidationError(f"{blocker}: this Problem Map item is not eligible for an ordinary Problem-to-Need mapping proposal.")
        expected_packet_reference = self.EVIDENCE_PACKET_READY_REFERENCES.get(problem_id)
        if not expected_packet_reference:
            raise ValidationError(
                f"{problem_id} has no completed, independently reviewed evidence packet; "
                "mapping proposal creation remains blocked."
            )

        canonical_need_id = self._required(canonical_need_id, "canonical_need_id").lower()
        if canonical_need_id not in CANONICAL_NEEDS:
            raise ValidationError(
                f"canonical_need_id must reference the controlled vocabulary: {sorted(CANONICAL_NEEDS)}"
            )
        source_problem_map_version = self._required(source_problem_map_version, "source_problem_map_version")
        if source_problem_map_version != self.PROBLEM_MAP_VERSION:
            raise ValidationError(f"Unsupported source_problem_map_version: {source_problem_map_version}")

        problem_definition_ref = self._required(problem_definition_ref, "problem_definition_ref")
        expected_definition_ref = f"SKIN_PROBLEM_SPACE_MAP_V0.1.md#{problem_id}"
        if problem_definition_ref != expected_definition_ref:
            raise ValidationError(
                f"problem_definition_ref must point to the exact source definition for {problem_id}: "
                f"{expected_definition_ref}"
            )
        owner = self._required(owner, "owner")
        rationale = self._required(rationale, "rationale")
        evidence_reference = self._required(evidence_reference, "evidence_reference")
        if evidence_reference != expected_packet_reference:
            raise ValidationError(
                f"evidence_reference must exactly match the independently reviewed packet "
                f"registered for {problem_id}."
            )
        idempotency_key = self._required(idempotency_key, "idempotency_key")
        if len(idempotency_key) < 8 or len(idempotency_key) > 128:
            raise ValidationError("idempotency_key must contain 8 to 128 characters.")

        mapping_key = hashlib.sha256(
            f"{problem_id}|{canonical_need_id}|{source_problem_map_version}".encode("utf-8")
        ).hexdigest()
        payload = {
            "problem_id": problem_id, "problem_definition_ref": problem_definition_ref,
            "canonical_need_id": canonical_need_id,
            "source_problem_map_version": source_problem_map_version,
            "owner": owner, "rationale": rationale,
            "evidence_reference": evidence_reference, "actor_id": actor_id,
        }
        fingerprint = self._fingerprint(payload)
        existing = self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.idempotency_key == idempotency_key
        ).first()
        if existing:
            if existing.request_fingerprint != fingerprint:
                raise ConflictError("idempotency_key was already used with a different mapping request.")
            return self.projection(existing)

        latest = self._latest_mapping(mapping_key)
        version = (latest.mapping_version + 1) if latest else 1
        row = ProblemNeedMapping(
            mapping_id=f"PNM-{uuid.uuid4().hex}",
            mapping_key=mapping_key,
            mapping_version=version,
            problem_id=problem_id,
            problem_definition_ref=problem_definition_ref,
            canonical_need_id=canonical_need_id,
            canonical_need_surface=CANONICAL_NEEDS[canonical_need_id],
            source_problem_map_version=source_problem_map_version,
            owner=owner,
            owner_actor_id=actor_id,
            rationale=rationale,
            evidence_reference=evidence_reference,
            idempotency_key=idempotency_key,
            request_fingerprint=fingerprint,
        )
        try:
            self.db.add(row)
            self.db.flush()
        except IntegrityError as exc:
            raise ConflictError("Mapping version or idempotency uniqueness constraint was violated.") from exc
        return self.projection(row)

    def decide(self, *, mapping_id, decision, reason, idempotency_key, actor_id, actor_roles):
        actor_id = self._required(actor_id, "authenticated actor_id")
        decision = self._required(decision, "decision").upper()
        reason = self._required(reason, "reason")
        idempotency_key = self._required(idempotency_key, "idempotency_key")
        roles = set(actor_roles or ())
        if decision in self.REVIEW_DECISIONS:
            if ROLE_REVIEWER_QA not in roles and ROLE_ADMIN not in roles:
                raise ValidationError("Reviewer/QA or Admin role is required for mapping review decisions.")
            actor_role = ROLE_REVIEWER_QA if ROLE_REVIEWER_QA in roles else ROLE_ADMIN
        elif decision in self.PO_DECISIONS:
            if ROLE_PO not in roles:
                raise ValidationError("An authenticated PO role is required for PO mapping decisions.")
            actor_role = ROLE_PO
        else:
            raise ValidationError("Unknown Problem-to-Need mapping decision.")

        mapping = self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.mapping_id == mapping_id
        ).first()
        if mapping is None:
            raise NotFoundError(f"ProblemNeedMapping {mapping_id} not found.")
        fingerprint = self._fingerprint({
            "mapping_id": mapping_id, "mapping_version": mapping.mapping_version,
            "decision": decision, "reason": reason, "actor_id": actor_id,
            "actor_role": actor_role,
        })
        existing = self.db.query(ProblemNeedMappingDecision).filter(
            ProblemNeedMappingDecision.idempotency_key == idempotency_key
        ).first()
        if existing:
            if existing.request_fingerprint != fingerprint:
                raise ConflictError("idempotency_key was already used with a different decision.")
            return existing

        self._assert_current(mapping)
        latest = self._latest_decision(mapping_id)
        latest_decision = latest.decision if latest else None

        # Enforce separation of duties by authenticated actor identity, not role labels alone.
        if actor_id == mapping.owner_actor_id:
            raise ValidationError("The mapping proposer cannot review or approve their own mapping.")
        if decision in self.PO_DECISIONS:
            latest_review = self._latest_review_decision(mapping_id)
            if latest_review is not None and actor_id == latest_review.actor_id:
                raise ValidationError("PO disposition must be performed by a different actor than the mapping reviewer.")
        if latest_decision in {"PO_REJECT_MAPPING", "PO_DEFER_MAPPING", "REVOKE_MAPPING"}:
            raise ValidationError(
                "This mapping version has a terminal PO disposition; create a new mapping revision before further review."
            )
        if latest_decision == "ACCEPT_MAPPING" and decision in self.REVIEW_DECISIONS:
            raise ValidationError("An accepted mapping must be revoked before a new reviewer disposition.")
        if decision == "ACCEPT_MAPPING" and mapping.problem_id in {"P01", "P02"}:
            raise ValidationError("P01/P02 Need eligibility remains deferred/unresolved in the owner-designated Problem Map records.")
        if (
            decision == "ACCEPT_MAPPING"
            and mapping.problem_id not in self.PO_ACCEPTANCE_READY_PROBLEM_IDS
        ):
            raise ValidationError(
                f"{mapping.problem_id} has no recorded source-level PO acceptance; "
                "PO mapping acceptance remains blocked."
            )
        if decision == "ACCEPT_MAPPING" and latest_decision != "CONFIRM_MAPPING":
            raise ValidationError("PO acceptance requires a prior CONFIRM_MAPPING reviewer decision on this exact version.")
        if decision == "REVOKE_MAPPING" and latest_decision != "ACCEPT_MAPPING":
            raise ValidationError("REVOKE_MAPPING requires a currently PO-accepted mapping.")
        if decision == "ACCEPT_MAPPING" and latest_decision == "ACCEPT_MAPPING":
            raise ConflictError("This mapping version is already PO-accepted.")
        if decision in {"PO_REJECT_MAPPING", "PO_DEFER_MAPPING"} and latest_decision == "ACCEPT_MAPPING":
            raise ValidationError("An accepted mapping must be revoked, not overwritten by a new disposition.")

        row = ProblemNeedMappingDecision(
            decision_id=f"PNMD-{uuid.uuid4().hex}",
            mapping_id=mapping.mapping_id,
            mapping_key=mapping.mapping_key,
            mapping_version=mapping.mapping_version,
            actor_id=actor_id,
            actor_role=actor_role,
            decision=decision,
            reason=reason,
            idempotency_key=idempotency_key,
            request_fingerprint=fingerprint,
            correlation_id=idempotency_key,
        )
        try:
            self.db.add(row)
            self.db.flush()
        except IntegrityError as exc:
            raise ConflictError("Mapping decision idempotency constraint was violated.") from exc
        return row

    def projection(self, mapping):
        latest = self._latest_decision(mapping.mapping_id)
        return {
            "mapping_id": mapping.mapping_id,
            "mapping_key": mapping.mapping_key,
            "mapping_version": mapping.mapping_version,
            "problem_id": mapping.problem_id,
            "problem_definition_ref": mapping.problem_definition_ref,
            "canonical_need_id": mapping.canonical_need_id,
            "canonical_need_surface": mapping.canonical_need_surface,
            "source_problem_map_version": mapping.source_problem_map_version,
            "owner": mapping.owner,
            "owner_actor_id": mapping.owner_actor_id,
            "rationale": mapping.rationale,
            "evidence_reference": mapping.evidence_reference,
            "created_at": mapping.created_at,
            "mapping_status": self.STATUS.get(latest.decision, "PENDING_REVIEW") if latest else "PENDING_REVIEW",
            "latest_decision": latest.decision if latest else None,
            "latest_decision_actor_id": latest.actor_id if latest else None,
            "latest_decision_actor_role": latest.actor_role if latest else None,
            "latest_decision_reason": latest.reason if latest else None,
            "latest_decision_at": latest.timestamp if latest else None,
        }

    def get(self, mapping_id):
        mapping = self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.mapping_id == mapping_id
        ).first()
        if mapping is None:
            raise NotFoundError(f"ProblemNeedMapping {mapping_id} not found.")
        return self.projection(mapping)

    def list(self, *, problem_id=None, canonical_need_id=None):
        query = self.db.query(ProblemNeedMapping)
        if problem_id:
            query = query.filter(ProblemNeedMapping.problem_id == problem_id.upper())
        if canonical_need_id:
            query = query.filter(ProblemNeedMapping.canonical_need_id == canonical_need_id.lower())
        rows = query.order_by(
            ProblemNeedMapping.problem_id.asc(),
            ProblemNeedMapping.canonical_need_id.asc(),
            ProblemNeedMapping.mapping_version.desc(),
        ).all()
        return [self.projection(row) for row in rows]

    def history(self, mapping_id):
        mapping = self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.mapping_id == mapping_id
        ).first()
        if mapping is None:
            raise NotFoundError(f"ProblemNeedMapping {mapping_id} not found.")
        revisions = self.db.query(ProblemNeedMapping).filter(
            ProblemNeedMapping.mapping_key == mapping.mapping_key
        ).order_by(ProblemNeedMapping.mapping_version.asc()).all()
        decisions = self.db.query(ProblemNeedMappingDecision).filter(
            ProblemNeedMappingDecision.mapping_key == mapping.mapping_key
        ).order_by(
            ProblemNeedMappingDecision.timestamp.asc(),
            ProblemNeedMappingDecision.decision_id.asc(),
        ).all()
        return {"mappings": [self.projection(row) for row in revisions], "decisions": decisions}
