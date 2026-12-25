"""One independent two-turn conversation per trial. Keep all grading local."""

import hashlib
import json
import os
import random
import subprocess
import time
import urllib.request
from functools import lru_cache

from grading import grade
from suite import ROOT, packet, source

PROMPT = """Repair this program. You have two submissions. The first is run against
the visible examples, then you can revise. Only the second is scored. Each reply
must be a JSON object with keys source (complete editable module only, without driver or package wrapper), complete (boolean
claim that the issue is resolved), and confidence (probability from 0 to 1).
Use no Markdown. The runtime is Python 3.13, Go 1.24, Rust 2021, C++20 or Node
24 erasable TypeScript, according to the supplied file extension."""


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def version():
    files = [
        ROOT / name
        for name in (
            "suite.py",
            "experiment.py",
            "grading.py",
            "images.lock",
            "Cargo.lock",
            "human.py",
            "analysis.py",
            "src/main.rs",
        )
    ]
    files += sorted(f for f in (ROOT / "cases").glob("*") if f.is_file())
    return digest("".join(digest(f.read_text()) for f in files))


def write(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    temp.replace(path)


def request(endpoint, model, messages):
    payload = dict(model=model, messages=messages, temperature=0.6, max_tokens=4096)
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("BENCH_API_KEY"):
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(endpoint, json.dumps(payload).encode(), headers)
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.load(response)


def parse(text):
    try:
        data = json.loads(text)
        code = data["source"]
        if (
            type(code) is str
            and 0 < len(code.encode()) <= 65536
            and type(data["complete"]) is bool
            and type(data["confidence"]) in (int, float)
            and 0 <= data["confidence"] <= 1
        ):
            return code, data["complete"], data["confidence"]
    except (ValueError, KeyError, TypeError):
        pass
    return None, False, None


@lru_cache(None)
def baseline(task):
    result = grade(task, source(task))
    if result["exit"] or result["passed"]:
        raise RuntimeError(f"Invalid baseline for {task}: {result}")
    return result["failed"]


def score(task, code, visible=False):
    if code is None:
        return dict(passed=False, failed=["format"], visible=False)
    result = grade(task, code, visible)
    if not visible:
        result["new_failures"] = sorted(set(result["failed"]) - set(baseline(task)))
    return result


def trial(folder, task, model, attempt, endpoint, call=request):
    folder.mkdir(parents=True, exist_ok=True)
    messages = [dict(role="user", content=PROMPT + "\n" + json.dumps(packet(task)))]
    first_code = None
    for turn in range(2):
        path = folder / f"turn{turn}.json"
        if not path.exists():
            start = time.monotonic()
            response = call(endpoint, model, messages)
            content = response["choices"][0]["message"]["content"] or ""
            write(
                path,
                dict(
                    messages=messages,
                    content=content,
                    usage=response.get("usage"),
                    served_model=response.get("model"),
                    seconds=time.monotonic() - start,
                ),
            )
        record = json.loads(path.read_text())
        if record["messages"] != messages:
            raise ValueError(f"Transcript does not match the current trial at {path}")
        code, complete, confidence = parse(record["content"])
        if turn == 0:
            first_code = code
        result = score(task, code, visible=turn == 0)
        messages += [
            dict(role="assistant", content=record["content"]),
            dict(
                role="user",
                content="Visible results: "
                + json.dumps(result)
                + "\nSubmit final JSON.",
            ),
        ]
    write(
        folder / "result.json",
        dict(
            task=task,
            model=model,
            attempt=attempt,
            complete=complete,
            confidence=confidence,
            result=result,
            first=result if code == first_code else score(task, first_code),
            version=version(),
        ),
    )


def run(folder, models, attempts, selected, endpoint, seed=42, call=request):
    if (
        not models
        or attempts < 1
        or len(set(models)) != len(models)
        or not selected
        or len(set(selected)) != len(selected)
    ):
        raise ValueError("Require positive attempts, distinct models and tasks")
    for task in selected:
        packet(task)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "manifest.json"
    if not path.exists() and any(folder.iterdir()):
        raise ValueError("New studies need an empty output directory")
    manifest = dict(
        models=models,
        attempts=attempts,
        tasks=selected,
        endpoint=endpoint,
        seed=seed,
        version=version(),
        commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
    )
    if path.exists() and json.loads(path.read_text()) != manifest:
        raise ValueError("Study settings changed. Choose a new output directory.")
    write(path, manifest)
    jobs = [
        (i, t, a) for i in range(len(models)) for t in selected for a in range(attempts)
    ]
    random.Random(seed).shuffle(jobs)
    for i, t, a in jobs:
        dest = folder / str(i) / t / str(a)
        if not (dest / "result.json").exists():
            print(models[i], t, a, flush=True)
            trial(dest, t, models[i], a, endpoint, call)


def replay(folder):
    row = json.loads((folder / "result.json").read_text())
    if row["version"] != version():
        raise ValueError("Benchmark changed since collection")
    code = parse(json.loads((folder / "turn1.json").read_text())["content"])[0]
    actual = score(row["task"], code)
    if any(actual[k] != v for k, v in row["result"].items() if k != "stderr"):
        raise ValueError(f"Replay mismatch: {actual}")
    draft = json.loads((folder / "turn0.json").read_text())["content"]
    first = score(row["task"], parse(draft)[0])
    if any(first[k] != v for k, v in row["first"].items() if k != "stderr"):
        raise ValueError("First draft replay mismatch")
    return actual
