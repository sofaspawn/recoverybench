"""Replay every distinct proposed module in its language container."""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from grading import grade
from pilot.local import SITES, edit, site
from suite import ROOT


def read(path):
    rows=json.loads(path.read_text())
    expected=[(f"{prefix}-{state}",731+i) for prefix in SITES
              for state in ("partial","misled") for i in range(5)]
    if [(r["task"],r["seed"]) for r in rows]!=expected:
        raise ValueError(f"Invalid pilot cells in {path}")
    return rows
