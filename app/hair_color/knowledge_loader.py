"""Load Bijourka mixing candidate knowledge and shade index."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_KNOWLEDGE_REL = Path(
    "docs/homepage/encyclopedia/hair-color/knowledge/bijourka_mixing_candidate_knowledge_v1.json"
)
_SHADE_REL = Path(
    "docs/homepage/encyclopedia/hair-color/knowledge/bijourka_shade_index_v1.json"
)


def _candidate_roots() -> list[Path]:
    here = Path(__file__).resolve()
    return [Path.cwd(), here.parents[2], here.parents[1]]


def _resolve(rel: Path) -> Path | None:
    for root in _candidate_roots():
        candidate = root / rel
        if candidate.is_file():
            return candidate
    return None


@lru_cache(maxsize=1)
def load_knowledge() -> dict[str, Any]:
    path = _resolve(_KNOWLEDGE_REL)
    if path is None:
        raise FileNotFoundError(
            "bijourka_mixing_candidate_knowledge_v1.json not found under "
            "docs/homepage/encyclopedia/hair-color/knowledge/"
        )
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("knowledge file must be a JSON object")

    # Merge full catalog shade index when not embedded
    if not data.get("shade_index"):
        shade_path = _resolve(_SHADE_REL)
        if shade_path is not None:
            with shade_path.open(encoding="utf-8") as fh:
                shades = json.load(fh)
            if isinstance(shades, list):
                data = {**data, "shade_index": shades}
    return data


def load_knowledge_from_dict(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("knowledge must be a dict")
    return data
