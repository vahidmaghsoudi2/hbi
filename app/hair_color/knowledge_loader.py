"""Load Bijourka mixing candidate knowledge for the hair-colour engine."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

# Repo-relative path (works when cwd is repo root or when resolved from this file)
_KNOWLEDGE_REL = Path(
    "docs/homepage/encyclopedia/hair-color/knowledge/bijourka_mixing_candidate_knowledge_v1.json"
)


def _candidate_roots() -> list[Path]:
    here = Path(__file__).resolve()
    return [
        Path.cwd(),
        here.parents[2],  # app/hair_color -> repo root
        here.parents[1],
    ]


def resolve_knowledge_path() -> Path | None:
    for root in _candidate_roots():
        candidate = root / _KNOWLEDGE_REL
        if candidate.is_file():
            return candidate
    return None


@lru_cache(maxsize=1)
def load_knowledge() -> dict[str, Any]:
    path = resolve_knowledge_path()
    if path is None:
        raise FileNotFoundError(
            "bijourka_mixing_candidate_knowledge_v1.json not found; "
            "expected under docs/homepage/encyclopedia/hair-color/knowledge/"
        )
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("knowledge file must be a JSON object")
    return data


def load_knowledge_from_dict(data: dict[str, Any]) -> dict[str, Any]:
    """Test helper: bypass file load."""
    if not isinstance(data, dict):
        raise ValueError("knowledge must be a dict")
    return data
