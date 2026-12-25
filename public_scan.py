"""Read two checksum-pinned public benchmark datasets as inert JSON."""

import gzip
import hashlib
import json
import urllib.request

from overlap import scan, shingles
from suite import ROOT, ISSUES, source, tasks

DATA = [
    (
        "https://raw.githubusercontent.com/openai/human-eval/master/data/HumanEval.jsonl.gz",
        "b796127e635a67f93fb35c04f4cb03cf06f38c8072ee7cee8833d7bee06979ef",
    ),
    (
        "https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl",
        "ccf64ceae9c5403bf50a044cb6d505bfd2a2963ee58338ba268fd65beab92a9f",
    ),
]


def benchmark_scan():
    result = {"exact_start_duplicates": scan()["duplicates"], "threshold": 0.65}
    signatures = {
        "prompt": {k: shingles(v.lower()) for k, v in ISSUES.items()},
        "code": {t: shingles(source(t)) for t in tasks() if not t.endswith("-misled")},
    }
    signatures["code"].update(
        {
            t.replace("-original", "-reference"): shingles(source(t, True))
            for t in tasks()
            if t.endswith("-original")
        }
    )
    for url, expected in DATA:
        path = ROOT / "build" / url.split("/")[-1]
        path.parent.mkdir(exist_ok=True)
        raw = (
            path.read_bytes()
            if path.exists()
            else urllib.request.urlopen(url, timeout=45).read()
        )
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Corpus digest mismatch for {url}")
        if not path.exists():
            path.write_bytes(raw)
        lines = (gzip.decompress(raw) if path.suffix == ".gz" else raw).splitlines()
        stats = dict(
            records=len(lines),
            sha256=expected,
            flags=[],
            max_jaccard=dict(prompt=0, code=0),
        )
        for line in lines:
            row = json.loads(line)
            for kind, text in [
                ("prompt", (row.get("text") or row.get("prompt", "")).lower()),
                ("code", row.get("code") or row.get("canonical_solution", "")),
            ]:
                other = shingles(text)
                for key, sig in signatures[kind].items():
                    common = len(sig & other)
                    score = common / (len(sig) + len(other) - common)
                    stats["max_jaccard"][kind] = max(stats["max_jaccard"][kind], score)
                    if score >= result["threshold"]:
                        stats["flags"].append([key, row["task_id"], kind, score])
        result[path.name] = stats
    return result


if __name__ == "__main__":
    observed = benchmark_scan()
    print(json.dumps(observed, indent=2))
    if observed != json.loads((ROOT / "evidence/overlap.json").read_text()):
        raise ValueError("Public corpus overlap changed. Inspect the new matches.")
