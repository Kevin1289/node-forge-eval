"""Aggregate graded candidates into results.json (incl. graphs for the viewer)."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from .models import Candidate, Task, Verdict


def build_results(graded: list[tuple[Task, Candidate, Verdict]], mode: str) -> dict:
    by_task: dict[str, dict] = {}
    order: list[str] = []
    for task, cand, verdict in graded:
        if task.id not in by_task:
            order.append(task.id)
            by_task[task.id] = {
                "id": task.id, "title": task.title, "category": task.category,
                "difficulty": task.difficulty, "prompt": task.prompt, "candidates": [],
            }
        by_task[task.id]["candidates"].append({
            "name": cand.name, "label": cand.label, "failure_class": cand.failure_class,
            "description": cand.description, "passed": verdict.passed,
            "detail": verdict.detail, "graph": cand.produced, "issues": verdict.issues,
        })

    tasks = [by_task[t] for t in order]
    categories = sorted({t["category"] for t in tasks})

    def score_model(name: str) -> dict:
        if name == "expert":
            pick = lambda cs: next((c for c in cs if c["label"] == "correct"), cs[0] if cs else None)
        else:
            pick = lambda cs: next((c for c in cs if c["label"] == "wrong"),
                                   next((c for c in cs if c["label"] == "correct"), None))
        per_cat = defaultdict(list)
        for te in tasks:
            c = pick(te["candidates"])
            if c:
                per_cat[te["category"]].append(1 if c["passed"] else 0)
        total = sum(len(v) for v in per_cat.values())
        solved = sum(sum(v) for v in per_cat.values())
        return {"model": name, "overall": round(solved / total, 4) if total else None,
                "solved": solved, "total": total,
                "by_category": {k: round(sum(v) / len(v), 4) for k, v in per_cat.items()}}

    leaderboard = [score_model("expert"), score_model("naive-llm")]

    tax: Counter = Counter()
    example: dict[str, str] = {}
    for te in tasks:
        for c in te["candidates"]:
            if c["label"] == "wrong" and not c["passed"] and c["failure_class"]:
                tax[c["failure_class"]] += 1
                example.setdefault(c["failure_class"], te["id"])
    failure_taxonomy = [{"failure_class": k, "count": v, "example_task": example[k]} for k, v in tax.most_common()]

    return {"suite": "node-forge-eval", "mode": mode, "categories": categories,
            "tasks": tasks, "leaderboard": leaderboard, "failure_taxonomy": failure_taxonomy}


def write_results(results: dict, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2))
