"""Isolated hair-colour consultation integration boundary."""

from app.hair_color.adapter import HairColorAdapter, AdapterContractError, EngineExecutionFailure
from app.hair_color.mixing_engine import MixingEngine
from app.hair_color.consultation_engine import ConsultationEngine, consult, ConsultationResult
from app.hair_color.permission_gate import assert_consult_allowed, build_audit_event, resolve_mixing_mode

__all__ = [
    "HairColorAdapter",
    "AdapterContractError",
    "EngineExecutionFailure",
    "MixingEngine",
    "ConsultationEngine",
    "consult",
    "ConsultationResult",
    "assert_consult_allowed",
    "build_audit_event",
    "resolve_mixing_mode",
]
