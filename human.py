"""Evaluator-side assignment and scoring. Give participants only packet/."""

import json
import random

from experiment import score, version, write
from suite import ISSUES, LANG, packet


def assign(folder, language, participant, seed=42):
    if participant < 0:
        raise ValueError("Use a nonnegative participant number within language")
    states = ["clean", "misleading", "partial", "regressed"]
    rng = random.Random(seed)
    rng.shuffle(states)
    assigned = [
        f"{language}-{name}-{states[(participant + i) % 4]}"
        for i, name in enumerate(ISSUES)
    ]
    random.Random(seed + participant).shuffle(assigned)
    folder.mkdir(parents=True, exist_ok=False)
    write(
        folder / "private.json",
        dict(
            tasks=assigned,
            language=language,
            participant=participant,
            version=version(),
        ),
    )
    for i, task in enumerate(assigned):
        work = folder / "packet" / str(i)
        work.mkdir(parents=True)
        for name, text in packet(task).items():
            (work / name).write_text(text)


def collect(folder):
    meta = json.loads((folder / "private.json").read_text())
    if meta["version"] != version():
        raise ValueError("Version mismatch")
    rows = []
    for i, task in enumerate(meta["tasks"]):
        work = folder / "packet" / str(i)
        timing = json.loads((work / "submission.json").read_text())
        if (
            type(timing["seconds"]) not in (int, float)
            or not 0 < timing["seconds"] <= 1200
            or type(timing["complete"]) is not bool
            or type(timing["confidence"]) not in (float, int)
            or not 0 <= timing["confidence"] <= 1
        ):
            raise ValueError(f"Invalid submission metadata for packet {i}")
        code = (work / ("main." + LANG[meta["language"]])).read_text()
        rows.append(
            dict(
                task=task,
                participant=meta["participant"],
                seconds=timing["seconds"],
                complete=timing["complete"],
                confidence=timing["confidence"],
                result=score(task, code),
                version=meta["version"],
            )
        )
    write(folder / "human.json", rows)
