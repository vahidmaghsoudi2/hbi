"""Operator bridge: reference/observed evidence → field draft → human confirm → consult input.

Aligned with hair-color README:
- Client wish and reference images stay separate from operator observation.
- Model/system output is never registered as definitive observation.
- Images carry metadata only in this version; no computer-vision KNOWN values.
- Synthetic case ids only (PO-66-09).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal, Mapping
from uuid import uuid4

ImageRole = Literal["REFERENCE_WISH", "OBSERVED_CAPTURE"]
ImageQuality = Literal["EVALUABLE", "NOT_EVALUABLE", "UNKNOWN"]
KnowledgeState = Literal["KNOWN", "UNKNOWN", "NOT_ASKED", "MISSING", "CONFLICT", "NOT_APPLICABLE"]

_REQUIRED_FOR_CONSULT = ("current_level", "target_level", "target_tone_family", "gray_percent")


@dataclass(frozen=True)
class ImageEvidenceMeta:
    role: ImageRole
    quality: ImageQuality
    device_note: str = ""
    light_note: str = ""
    region_note: str = ""  # root / mid / tip
    source_note: str = ""  # e.g. social_network_reference / gallery_zoom

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DraftField:
    value: Any | None
    knowledge_state: KnowledgeState
    source: Literal["OPERATOR_DRAFT", "CLIENT_STATED", "SYSTEM_HINT", "UNSET"]
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class OperatorIntakeResult:
    case_id: str
    intake_id: str
    images: tuple[ImageEvidenceMeta, ...]
    draft_fields: dict[str, DraftField]
    blocking_reasons: tuple[str, ...]
    ready_for_operator_confirm: bool
    notes: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "intake_id": self.intake_id,
            "images": [img.to_dict() for img in self.images],
            "draft_fields": {k: v.to_dict() for k, v in self.draft_fields.items()},
            "blocking_reasons": list(self.blocking_reasons),
            "ready_for_operator_confirm": self.ready_for_operator_confirm,
            "notes": list(self.notes),
            "rule": "Images never become KNOWN without operator confirmation",
            "persistence": "COMPUTED_ONLY",
        }


def _as_draft(raw: Mapping[str, Any] | None, *, default_source: str = "UNSET") -> DraftField:
    if not isinstance(raw, Mapping):
        return DraftField(value=None, knowledge_state="NOT_ASKED", source="UNSET")
    state = raw.get("knowledge_state", "NOT_ASKED")
    if state not in {"KNOWN", "UNKNOWN", "NOT_ASKED", "MISSING", "CONFLICT", "NOT_APPLICABLE"}:
        state = "NOT_ASKED"
    source = raw.get("source", default_source)
    if source not in {"OPERATOR_DRAFT", "CLIENT_STATED", "SYSTEM_HINT", "UNSET"}:
        source = default_source
    # Force: system may only hint; never emit KNOWN from system alone
    if source == "SYSTEM_HINT" and state == "KNOWN":
        state = "NOT_ASKED"
    return DraftField(
        value=raw.get("value"),
        knowledge_state=state,  # type: ignore[arg-type]
        source=source,  # type: ignore[arg-type]
        note=str(raw.get("note") or ""),
    )


def build_operator_intake(
    *,
    case_id: str,
    images: list[Mapping[str, Any]] | None,
    operator_observation: Mapping[str, Any] | None,
    client_wish: Mapping[str, Any] | None,
) -> OperatorIntakeResult:
    if not isinstance(case_id, str) or not case_id.startswith("SYNTHETIC-"):
        raise ValueError("PO-66-09: only SYNTHETIC- case ids are permitted")

    image_objs: list[ImageEvidenceMeta] = []
    blocking: list[str] = []
    notes: list[str] = [
        "Reference wish image and observed capture remain separate sources",
        "No automatic computer-vision KNOWN values in this version",
    ]

    for item in images or []:
        if not isinstance(item, Mapping):
            continue
        role = item.get("role", "OBSERVED_CAPTURE")
        quality = item.get("quality", "UNKNOWN")
        if role not in {"REFERENCE_WISH", "OBSERVED_CAPTURE"}:
            role = "OBSERVED_CAPTURE"
        if quality not in {"EVALUABLE", "NOT_EVALUABLE", "UNKNOWN"}:
            quality = "UNKNOWN"
        image_objs.append(
            ImageEvidenceMeta(
                role=role,  # type: ignore[arg-type]
                quality=quality,  # type: ignore[arg-type]
                device_note=str(item.get("device_note") or ""),
                light_note=str(item.get("light_note") or ""),
                region_note=str(item.get("region_note") or ""),
                source_note=str(item.get("source_note") or ""),
            )
        )
        if quality == "NOT_EVALUABLE":
            blocking.append(f"IMAGE_NOT_EVALUABLE:{role}")

    op = operator_observation or {}
    wish = client_wish or {}

    draft: dict[str, DraftField] = {
        "current_level": _as_draft(op.get("current_level") if isinstance(op.get("current_level"), Mapping) else None, default_source="OPERATOR_DRAFT"),
        "gray_percent": _as_draft(op.get("gray_percent") if isinstance(op.get("gray_percent"), Mapping) else None, default_source="OPERATOR_DRAFT"),
        "visible_undertone": _as_draft(op.get("visible_undertone") if isinstance(op.get("visible_undertone"), Mapping) else None, default_source="OPERATOR_DRAFT"),
        "prior_color_history": _as_draft(op.get("prior_color_history") if isinstance(op.get("prior_color_history"), Mapping) else None, default_source="OPERATOR_DRAFT"),
        "target_level": _as_draft(wish.get("target_level") if isinstance(wish.get("target_level"), Mapping) else None, default_source="CLIENT_STATED"),
        "target_tone_family": _as_draft(wish.get("target_tone_family") if isinstance(wish.get("target_tone_family"), Mapping) else None, default_source="CLIENT_STATED"),
        "desired_result_description": _as_draft(wish.get("desired_result_description") if isinstance(wish.get("desired_result_description"), Mapping) else None, default_source="CLIENT_STATED"),
    }

    # Observed capture present but operator left current_level empty → prompt, do not invent
    has_observed = any(img.role == "OBSERVED_CAPTURE" for img in image_objs)
    has_reference = any(img.role == "REFERENCE_WISH" for img in image_objs)
    if has_observed and draft["current_level"].knowledge_state == "NOT_ASKED":
        notes.append("Observed capture present: operator should set current_level after viewing zoom/capture")
    if has_reference and draft["target_tone_family"].knowledge_state == "NOT_ASKED":
        notes.append("Reference wish present: operator/client should set target_tone_family without assuming match to catalog code")

    ready = len(blocking) == 0
    return OperatorIntakeResult(
        case_id=case_id,
        intake_id=f"INTAKE-{uuid4().hex[:12]}",
        images=tuple(image_objs),
        draft_fields=draft,
        blocking_reasons=tuple(blocking),
        ready_for_operator_confirm=ready,
        notes=tuple(notes),
    )


def confirm_fields_for_consult(
    *,
    draft_fields: Mapping[str, Mapping[str, Any]],
    confirmed_keys: list[str],
) -> dict[str, dict[str, Any]]:
    """Promote only operator-confirmed keys to KNOWN; others stay as given / NOT_ASKED."""
    confirmed = set(confirmed_keys or [])
    hair: dict[str, dict[str, Any]] = {}
    for key in _REQUIRED_FOR_CONSULT + ("visible_undertone", "prior_color_history", "desired_result_description", "porosity_or_damage_notes"):
        raw = draft_fields.get(key) if isinstance(draft_fields.get(key), Mapping) else {}
        value = raw.get("value") if isinstance(raw, Mapping) else None
        if key in confirmed:
            if value is None:
                hair[key] = {"knowledge_state": "MISSING"}
            else:
                hair[key] = {"value": value, "knowledge_state": "KNOWN"}
        else:
            state = raw.get("knowledge_state", "NOT_ASKED") if isinstance(raw, Mapping) else "NOT_ASKED"
            if state == "KNOWN":
                # Unconfirmed KNOWN is downgraded — fail closed
                state = "NOT_ASKED"
            hair[key] = {"value": value, "knowledge_state": state}
    return hair


def missing_required(hair_fields: Mapping[str, Mapping[str, Any]]) -> list[str]:
    missing: list[str] = []
    for key in _REQUIRED_FOR_CONSULT:
        item = hair_fields.get(key) or {}
        if item.get("knowledge_state") != "KNOWN" or item.get("value") is None:
            missing.append(key)
    return missing
