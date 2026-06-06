"""Export AI-training data: records + chosen(valid)/rejected(corrupt) graph pairs."""
from __future__ import annotations

import json
from pathlib import Path

from . import loader, runner

ROOT = Path(__file__).resolve().parent.parent


def build() -> tuple[list[dict], list[dict]]:
    records, pairs = [], []
    for task, cands in loader.load_all():
        for c in cands:
            v = runner.run_offline(task, c)
            records.append({
                "task_id": task.id, "category": task.category, "difficulty": task.difficulty,
                "prompt": task.prompt, "candidate": c.name, "label": c.label,
                "failure_class": c.failure_class, "rationale": c.description,
                "graph": c.produced, "valid": v.passed, "issues": v.issues,
            })
        correct = next((c for c in cands if c.label == "correct"), None)
        if correct:
            for c in cands:
                if c.label == "wrong":
                    pairs.append({
                        "task_id": task.id, "category": task.category, "prompt": task.prompt,
                        "chosen": {"graph": correct.produced},
                        "rejected": {"graph": c.produced},
                        "failure_class": c.failure_class, "why_rejected": c.description,
                    })
    return records, pairs


def write(out_dir: Path) -> tuple[int, int]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records, pairs = build()
    (out_dir / "records.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n")
    (out_dir / "preference_pairs.jsonl").write_text("\n".join(json.dumps(p) for p in pairs) + "\n")
    return len(records), len(pairs)
