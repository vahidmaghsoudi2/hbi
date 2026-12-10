"""Isolated hair-colour consultation integration boundary."""

from app.hair_color.adapter import HairColorAdapter, AdapterContractError, EngineExecutionFailure
from app.hair_color.mixing_engine import MixingEngine

__all__ = [
    "HairColorAdapter",
    "AdapterContractError",
    "EngineExecutionFailure",
    "MixingEngine",
]
