"""Exact start collisions plus lexical overlap against a supplied source corpus."""

import re
from itertools import combinations
from experiment import digest
from suite import LANG, source, tasks


def shingles(text):
    tokens = re.findall(r"\w+|[^\s\w]", text)
    return {tuple(tokens[i : i + 7]) for i in range(len(tokens) - 6)}


def scan(corpus=None):
    starts = {task: source(task) for task in tasks() if not task.endswith("-misled")}
    hashes = {t: digest(s) for t, s in starts.items()}
    duplicates = [[a, b] for a, b in combinations(starts, 2) if hashes[a] == hashes[b]]
    hits, count = [], 0
    if corpus is not None:
        if not corpus.is_dir():
            raise ValueError("Expected a directory of source files")
        signatures = {task: shingles(code) for task, code in starts.items()}
        for path in sorted(corpus.rglob("*")):
            if not path.is_file() or path.suffix[1:] not in LANG.values():
                continue
            count += 1
            other = shingles(path.read_text(errors="replace"))
            for task, sig in signatures.items():
                similarity = len(sig & other) / len(sig | other)
                if similarity >= 0.65:
                    hits.append(
                        dict(
                            file=str(path.relative_to(corpus)),
                            task=task,
                            jaccard=similarity,
                        )
                    )
    return dict(
        start_sha256=hashes, duplicates=duplicates, corpus_files=count, matches=hits
    )
