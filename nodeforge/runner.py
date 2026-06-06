"""Grade candidates by validating their (possibly corrupted) graphs."""
from __future__ import annotations

from typing import Any

from .models import Candidate, Task, Verdict
from .verifiers import get_verifier


def grade_produced(task: Task, produced: Any) -> Verdict:
    return get_verifier("graph_valid")(task, produced, {})


def run_offline(task: Task, candidate: Candidate) -> Verdict:
    if candidate.produced is None:
        return Verdict(False, 0.0, f"candidate '{candidate.name}' has no graph", [])
    return grade_produced(task, candidate.produced)
