"""A graph passes iff the validator finds no structural issues."""
from __future__ import annotations

from typing import Any

from ..models import Task, Verdict
from ..validator import validate


def verify(task: Task, produced: Any, params: dict) -> Verdict:
    if not isinstance(produced, dict):
        return Verdict(False, 0.0, "no graph", [])
    issues = validate(produced)
    if not issues:
        n = len(produced.get("nodes", []))
        return Verdict(True, 1.0, f"valid graph ({n} nodes, all sockets/types/topology OK)", [])
    kinds = sorted({i["type"] for i in issues})
    return Verdict(False, 0.0, "; ".join(f"{i['type']}: {i['detail']}" for i in issues[:4]), issues)
