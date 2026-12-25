"""Render the static dashboard from graded transcripts and public task packets."""
import json
from pilot.archive import load, paths
from pilot.local import SITES, site
from suite import ROOT, issue, packet, tasks

DOCS = ROOT / "docs"
NAMES = {
    "feed": "Keyset pagination", "savepoints": "Nested rollback", "records": "Quoted CSV",
    "preview": "UTF-8 previews", "coverage": "Byte-range coverage", "recency": "LRU eviction",
    "frames": "Fragmented frames", "blocks": "Aligned allocation", "median": "Signed median",
    "limiter": "Rolling quotas", "queue": "Queue cancellation", "paths": "Lexical paths",
    "forms": "Form decoding", "refunds": "Refund rounding", "revisions": "Event revisions",
}


def catalog():
    for task in tasks():
        if not task.endswith("-partial"):
            continue
        prefix = task.removesuffix("-partial")
        lang, name, _ = task.split("-")
        spec = issue(task)
        yield dict(id=prefix, lang=lang, name=NAMES[name], contract=spec.contract,
                   examples=packet(task)["examples.txt"], note=spec.diagnosis,
                   original=site(task).strip() if prefix in SITES else None)
