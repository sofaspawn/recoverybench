"""Replay every distinct proposed module in its language container."""

import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from grading import grade
from pilot.local import SITES, edit, site
from suite import ROOT


def read(path):
    rows = json.loads(path.read_text())
    return validate(rows)


def validate(rows):
    expected = [
        (f"{prefix}-{state}", 731 + i)
        for prefix in SITES
        for state in ("partial", "misled")
        for i in range(5)
    ]
    if [(r["task"], r["seed"]) for r in rows] != expected:
        raise ValueError("Pilot arms or seeds are missing or out of order")
    return rows


def replay(rows):
    jobs = {}
    with ThreadPoolExecutor(3) as pool:
        for row in rows:
            task = row["task"]
            code = edit(task, row["text"])
            if code not in jobs:
                jobs[code] = pool.submit(grade, task, code)
        for row in rows:
            task = row["task"]
            result = jobs[edit(task, row["text"])].result()
            row["outcome"] = (
                "pass"
                if result["passed"]
                else "execution"
                if result["exit"]
                else "unchanged"
                if row["text"].strip() == site(task).strip()
                else "hidden"
                if result["visible"]
                else "visible"
            )
    return rows


def paths():
    return [
        ROOT / "pilot" / (Path(url).stem + ".json")
        for url in (ROOT / "pilot/models.txt").read_text().splitlines()
    ]


if __name__ == "__main__":
    for path in paths():
        rows = replay(read(path))
        print(path.stem, "".join(r["outcome"][0] for r in rows), flush=True)
        (ROOT / "build" / path.name).write_text(json.dumps(rows, indent=2))
