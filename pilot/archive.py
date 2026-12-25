"""Each JSONL row is one arm, with attempts in seed order."""
import json
from pilot.score import paths, read, replay
from suite import ROOT


def freeze(rows):
    return "".join(json.dumps(rows[i:i+5],separators=(",",":"))+"\n"
                   for i in range(0,len(rows),5))


def load(path):
    return [row for line in path.with_suffix(".jsonl").read_text().splitlines()
            for row in json.loads(line)]
