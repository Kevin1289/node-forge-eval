"""Load the Blender node-definition catalog."""
from __future__ import annotations

import functools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@functools.lru_cache(maxsize=1)
def load_catalog() -> dict:
    return json.loads((ROOT / "catalog.json").read_text())
