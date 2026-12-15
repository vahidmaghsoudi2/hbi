"""Single read/projection boundary for ProfileFact-backed consultation context."""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.customer import Customer
from app.models.profile_fact import PROFILE_FACT_KEYS, ProfileFact


CONTEXT_KEYS = PROFILE_FACT_KEYS
TRUSTED_STATUS = "ACTIVE"
UNKNOWN_STATES = frozenset({"UNKNOWN", "PREFER_NOT_TO_SAY", "NOT_APPLICABLE"})


class ProfileFactContextService:
    """Build the read-only consultation profile without changing ProfileFact state."""

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _present(value: Any) -> bool:
        if value is None or value == "":
            return False
        if isinstance(value, (list, tuple, set)):
            return any(str(item).strip() for item in value)
        return bool(str(value).strip())

    @staticmethod
    def _trace_entry(*, source: str, value: Any = None, fact_id: Optional[str] = None,
                     value_state: Optional[str] = None, provenance: Optional[str] = None) -> Dict[str, Any]:
        entry: Dict[str, Any] = {"source": source}
        if value is not None:
            entry["value"] = value
        if fact_id is not None:
            entry["profile_fact_id"] = fact_id
        if value_state is not None:
            entry["value_state"] = value_state
        if provenance is not None:
            entry["provenance"] = provenance
        return entry

    @classmethod
    def _sanitize_historical_profile(cls, value: Any) -> Any:
        """Keep structured historical profile fields; drop free-text note channels."""
        excluded_keys = {
            "notes", "note", "operator_notes", "operator_note", "internal_notes",
            "staff_notes", "customer_notes", "operator_observation",
            "customer_description", "description", "free_text",
            "legacy_observations", "reason", "comment", "comments",
        }
        if isinstance(value, dict):
            result = {}
            for key, item in value.items():
                normalized_key = str(key).strip().lower()
                if normalized_key in excluded_keys or normalized_key.endswith("_notes"):
                    continue
                sanitized = cls._sanitize_historical_profile(item)
                if sanitized not in ({}, [], None, ""):
                    result[str(key)] = sanitized
            return result
        if isinstance(value, list):
            return [
                sanitized
                for item in value
                if (sanitized := cls._sanitize_historical_profile(item)) not in ({}, [], None, "")
            ]
        if isinstance(value, str):
            return value.strip()
        return value

    def build(self, case: Case, current_input: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build consultation context using only values explicitly confirmed for this visit.

        Stored profile facts and legacy profile fields are returned as historical
        trace data. ACTIVE is a storage lifecycle state, not proof that a changing
        customer attribute is still current today.
        """
        customer = self.db.get(Customer, case.customer_id)
        if customer is None:
            raise ValueError("Customer not found")

        current = dict(current_input or {})
        profile: Dict[str, Any] = {}
        trace: Dict[str, Any] = {
            "version": "2",
            "sources": {},
            "excluded": [],
            "conflicts": [],
            "unknowns": [],
            "historical": [],
            "historical_profile_snapshot": {},
        }

        raw_profile = getattr(customer, "observations", None)
        if raw_profile:
            try:
                stored_document = json.loads(raw_profile)
            except (TypeError, ValueError):
                stored_document = None
            if (
                isinstance(stored_document, dict)
                and stored_document.get("schema_version") == 1
                and isinstance(stored_document.get("current"), dict)
            ):
                snapshot = {}
                historical_sections = {
                    "skin_baseline", "skin_concerns", "hair_baseline", "scalp_baseline",
                    "current_routine", "previous_products_treatments",
                    "lifestyle_environment", "goals_preferences",
                }
                collection_sections = {
                    "skin_concerns", "current_routine", "previous_products_treatments",
                }
                for section, section_value in stored_document["current"].items():
                    # Only recommendation-relevant structured sections are
                    # projected. Identity, medical history, documents, and
                    # follow-up notes require separate current confirmation.
                    if section not in historical_sections:
                        continue
                    if section in collection_sections:
                        if not isinstance(section_value, list):
                            continue
                        section_value = [
                            item for item in section_value if isinstance(item, dict)
                        ]
                    elif not isinstance(section_value, dict):
                        continue
                    sanitized = self._sanitize_historical_profile(section_value)
                    if sanitized not in ({}, [], None, ""):
                        snapshot[str(section)] = sanitized
                trace["historical_profile_snapshot"] = snapshot

        legacy = {
            "skin_profile": getattr(customer, "skin_profile", None),
            "hair_profile": getattr(customer, "hair_profile", None),
            "scalp_profile": getattr(customer, "scalp_profile", None),
            "age_range": getattr(customer, "age_range", None),
            "concerns": getattr(customer, "concerns", None),
        }
        operator_notes = getattr(customer, "operator_notes", None)
        if self._present(operator_notes) or any(
            key in current for key in ("operator_notes", "operator_note", "internal_notes")
        ):
            trace["excluded"].append({
                "attribute_key": "operator_notes",
                "reason": "free_text_operator_note_is_not_a_consultation_fact",
            })

        facts = (
            self.db.query(ProfileFact)
            .filter(
                ProfileFact.customer_id == case.customer_id,
                ProfileFact.attribute_key.in_(CONTEXT_KEYS),
            )
            .order_by(ProfileFact.created_at.asc(), ProfileFact.profile_fact_id.asc())
            .all()
        )
        active_by_key: Dict[str, list[ProfileFact]] = {key: [] for key in CONTEXT_KEYS}
        for fact in facts:
            if fact.status != TRUSTED_STATUS:
                trace["excluded"].append({
                    "profile_fact_id": fact.profile_fact_id,
                    "attribute_key": fact.attribute_key,
                    "status": fact.status,
                    "reason": "non_trusted_lifecycle_state",
                })
                continue
            active_by_key[fact.attribute_key].append(fact)

        for key in CONTEXT_KEYS:
            current_value = current.get(key)
            active = active_by_key[key]
            if self._present(current_value):
                profile[key] = current_value
                trace["sources"][key] = self._trace_entry(
                    source="CURRENT_CONSULTATION",
                    value=current_value,
                )
                for fact in active:
                    trace["historical"].append({
                        "attribute_key": key,
                        "source": "PROFILE_FACT",
                        "profile_fact_id": fact.profile_fact_id,
                        "value": fact.value,
                        "value_state": fact.value_state,
                        "provenance": fact.provenance,
                        "reason": "current_consultation_value_takes_precedence",
                    })
                if self._present(legacy[key]):
                    trace["historical"].append({
                        "attribute_key": key,
                        "source": "CUSTOMER_LEGACY",
                        "value": legacy[key],
                        "reason": "stored_value_requires_current_customer_confirmation",
                    })
                continue

            if len(active) > 1:
                conflict = {
                    "attribute_key": key,
                    "state": "CONFLICTED",
                    "profile_fact_ids": [fact.profile_fact_id for fact in active],
                    "values": [fact.value for fact in active],
                    "provenances": [fact.provenance for fact in active],
                }
                trace["conflicts"].append(conflict)
                trace["sources"][key] = {
                    "source": "STORED_PROFILE_CONFLICT_REQUIRES_RESOLUTION",
                    "value_state": "CONFLICTED",
                    "profile_fact_ids": conflict["profile_fact_ids"],
                }
                for fact in active:
                    trace["historical"].append({
                        "attribute_key": key,
                        "source": "PROFILE_FACT",
                        "profile_fact_id": fact.profile_fact_id,
                        "value": fact.value,
                        "value_state": fact.value_state,
                        "provenance": fact.provenance,
                        "reason": "multiple_active_versions_are_not_current_evidence",
                    })
            elif len(active) == 1:
                fact = active[0]
                trace["sources"][key] = self._trace_entry(
                    source="STORED_PROFILE_REQUIRES_CONFIRMATION",
                    fact_id=fact.profile_fact_id,
                    value_state=fact.value_state,
                    provenance=fact.provenance,
                )
                trace["historical"].append({
                    "attribute_key": key,
                    "source": "PROFILE_FACT",
                    "profile_fact_id": fact.profile_fact_id,
                    "value": fact.value,
                    "value_state": fact.value_state,
                    "provenance": fact.provenance,
                    "reason": "stored_profile_fact_requires_current_customer_confirmation",
                })
                if fact.value_state in UNKNOWN_STATES:
                    trace["unknowns"].append({
                        "attribute_key": key,
                        "value_state": fact.value_state,
                        "profile_fact_id": fact.profile_fact_id,
                        "provenance": fact.provenance,
                    })

            if self._present(legacy[key]):
                trace["historical"].append({
                    "attribute_key": key,
                    "source": "CUSTOMER_LEGACY",
                    "value": legacy[key],
                    "reason": "legacy_profile_value_requires_current_customer_confirmation",
                })
                if key not in trace["sources"]:
                    trace["sources"][key] = self._trace_entry(
                        source="CUSTOMER_LEGACY_REQUIRES_CONFIRMATION",
                    )

        # Structured current-consultation inputs outside the ProfileFact taxonomy
        # may still be passed through, but operator-authored free text is never
        # promoted to a customer fact.
        for key, value in current.items():
            if key in {"operator_notes", "operator_note", "internal_notes"}:
                continue
            if key not in CONTEXT_KEYS and self._present(value):
                profile[key] = value
                trace["sources"][key] = self._trace_entry(
                    source="CURRENT_CONSULTATION",
                    value=value,
                )

        # Keep profile dimensions separate from the active concern/Need surface.
        # Stored dimensions stay in trace.historical until the customer confirms
        # them during this consultation.

        profile["customer_id"] = case.customer_id
        profile["_profile_fact_context"] = trace
        return profile
