"""Each JSONL row is one arm, with attempts in seed order."""

import json
from pilot.score import paths, validate, replay


def freeze(rows):
    return "".join(
        json.dumps(rows[i : i + 5], separators=(",", ":")) + "\n"
        for i in range(0, len(rows), 5)
    )


def load(path):
    return validate(
        [
            row
            for line in path.with_suffix(".jsonl").read_text().splitlines()
            for row in json.loads(line)
        ]
    )


def verify():
    for path in paths():
        rows = load(path)
        expected = [r["outcome"] for r in rows]
        actual = [r["outcome"] for r in replay(rows)]
        if actual != expected:
            raise ValueError(f"Pilot grading changed for {path.name}")
        print(path.stem, len(rows), "outcomes reproduced", flush=True)


if __name__ == "__main__":
    verify()
