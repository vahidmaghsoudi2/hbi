"""Permission gate and audit trail for hair-colour mixing consultation.

Default mode is synthetic_only. Production client display remains off until
explicit PO-authorized mode change. No database writes.
"""
from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal, Mapping
from uuid import uuid4

MixingMode = Literal["off", "synthetic_only", "candidate"]

_VALID_MODES = frozenset({"off", "synthetic_only", "candidate"})
_ENV_KEY = "HBI_HAIR_MIXING_MODE"
_DEFAULT_MODE: MixingMode = "synthetic_only"


def resolve_mixing_mode(env: Mapping[str, str] | None = None) -> MixingMode:
    source = env if env is not None else os.environ
    raw = str(source.get(_ENV_KEY, _DEFAULT_MODE)).strip().lower()
    if raw in _VALID_MODES:
        return raw  # type: ignore[return-value]
    # Unknown value fails closed
    return "off"


def assert_consult_allowed(
    *,
    case_id: str,
    mode: MixingMode | None = None,
) -> None:
    """Raise PermissionError when consult must not proceed."""
    active = mode if mode is not None else resolve_mixing_mode()
    if active == "off":
        raise PermissionError("HAIR_MIXING_DISABLED: mixing consultation is switched off")
    if not isinstance(case_id, str) or not case_id.startswith("SYNTHETIC-"):
        # Real client cases remain blocked in all current modes
        raise PermissionError("HAIR_MIXING_SYNTHETIC_ONLY: only SYNTHETIC- case ids are permitted")
    if active not in {"synthetic_only", "candidate"}:
        raise PermissionError("HAIR_MIXING_DISABLED: unsupported mode")


@dataclass(frozen=True)
class MixingAuditEvent:
    audit_id: str
    timestamp_utc: str
    case_id: str
    request_id: str
    mode: MixingMode
    engine_state: str | None
    consultation_status: str | None
    reason_codes: tuple[str, ...]
    option_count: int
    knowledge_gap: bool
    data_gap: bool
    chemical_execution: Literal["PROHIBITED"]
    persistence: Literal["COMPUTED_ONLY"]
    notes: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_audit_event(
    *,
    case_id: str,
    request_id: str,
    mode: MixingMode,
    consultation: Mapping[str, Any] | None,
    notes: list[str] | None = None,
) -> MixingAuditEvent:
    reason_codes: list[str] = []
    engine_state = None
    consultation_status = None
    option_count = 0
    if isinstance(consultation, Mapping):
        engine_state = consultation.get("engine_state") if isinstance(consultation.get("engine_state"), str) else None
        consultation_status = (
            consultation.get("consultation_status")
            if isinstance(consultation.get("consultation_status"), str)
            else None
        )
        raw_reasons = consultation.get("reason_codes") or []
        if isinstance(raw_reasons, list):
            reason_codes = [c for c in raw_reasons if isinstance(c, str)]
        options = consultation.get("options") or []
        if isinstance(options, list):
            option_count = len(options)

    return MixingAuditEvent(
        audit_id=f"AUD-MIX-{uuid4().hex[:12]}",
        timestamp_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        case_id=case_id,
        request_id=request_id,
        mode=mode,
        engine_state=engine_state,
        consultation_status=consultation_status,
        reason_codes=tuple(reason_codes),
        option_count=option_count,
        knowledge_gap="KNOWLEDGE_GAP" in reason_codes,
        data_gap="DATA_GAP" in reason_codes,
        chemical_execution="PROHIBITED",
        persistence="COMPUTED_ONLY",
        notes=tuple(notes or ()),
    )
