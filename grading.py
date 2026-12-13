import random
import subprocess
import tempfile
from pathlib import Path
from suite import ROOT, VISIBLE, oracle, source, tasks

PROBES = {
    "ledger": {
        "retry": "1 1 11 2 1 5 1 1 11",
        "empty_retry": "1 2 10 1 1 3 2 1 5 1 1 3",
        "duplicate": "1 2 3 1 2 4",
    },
    "leases": {
        "boundary": "1 1 7 2 1 7",
        "late": "1 1 1 2 1 3",
        "renew": "1 1 2 1 1 6 2 1 6",
        "shorten": "1 1 8 1 1 2 2 1 5",
    },
    "rooms": {
        "down": "1 1 4 1 2 2 1 1 2 2 1 1",
        "up": "1 1 2 1 2 4 1 1 4 2 1 1",
        "repeat": "1 1 8 1 1 8",
    },
}


def cases(scenario, visible=False):
    result = {f"example{i}": s for i, s in enumerate(VISIBLE[scenario])}
    if not visible:
        result.update(PROBES[scenario])
        rng = random.Random(971)
        for i in range(64):
            result[f"trace{i}"] = " ".join(
                f"{rng.choice([1, 1, 2])} {rng.randint(1, 5)} {rng.randint(1, 20)}"
                for _ in range(100 if i == 0 else 32)
            )
    return result


def grade(task, code, visible=False):
    lang, scenario, _ = task.split("-")
    tests = cases(scenario, visible)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "submission"
        path.write_text(code)
        p = subprocess.run(
            [ROOT / "target/debug/recoverybench", lang, path],
            input=("\n".join(tests.values()) + "\n").encode(),
            capture_output=True,
        )
    if p.returncode in (125, 126, 127):
        raise RuntimeError(p.stderr.decode(errors="replace"))
    lines = p.stdout.decode(errors="replace").splitlines()
    failed = [
        name
        for i, (name, s) in enumerate(tests.items())
        if i >= len(lines) or lines[i] != oracle(scenario, s)
    ]
    if len(lines) > len(tests):
        failed.append("extra_output")
    if p.returncode:
        failed.append("execution")
    result = dict(
        passed=not failed,
        failed=failed,
        exit=p.returncode,
        stderr=p.stderr.decode(errors="replace")[:2000] if p.returncode else "",
        visible=not p.returncode
        and not any(x.startswith("example") or x == "extra_output" for x in failed),
    )

    if visible:
        result["actual"] = [line[:500] for line in lines[: len(tests)]]
    return result


def audit(task):
    checks = []
    if task.endswith("-clean"):
        checks.append((True, grade(task, source(task, True))))
    checks.append((False, grade(task, source(task))))
    for reference, result in checks:
        if (
            result["exit"]
            or result["passed"] != reference
            or (
                not reference
                and not set(result["failed"]).intersection(PROBES[task.split("-")[1]])
            )
        ):
            raise RuntimeError((task, reference, result))
    return task, checks[-1][1]["failed"]


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(4) as pool:
        for task, failures in pool.map(audit, tasks()):
            print(task, *[x for x in failures if not x.startswith("trace")], flush=True)
