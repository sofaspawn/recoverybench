"""The host alone holds expected answers. All candidate outputs are untrusted."""

import subprocess
import tempfile
from pathlib import Path
from suite import ROOT, executable, issue, source


def evaluate(task, code, checks):
    program = executable(task, code)
    if len(program.encode()) > 65536:
        return dict(
            passed=False,
            visible=False,
            exit=1,
            failed=["size"],
            stderr="Module too large",
        )
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "submission"
        path.write_text(program)
        proc = subprocess.run(
            [ROOT / "target/debug/recoverybench", task.split("-")[0], path],
            input="".join(s + "\n" for s, _ in checks.values()).encode(),
            capture_output=True,
        )
    if proc.returncode in (125, 126, 127) or proc.returncode < 0:
        raise RuntimeError(proc.stderr.decode(errors="replace"))
    lines = proc.stdout.split(b"\n")
    if lines[-1] == b"":
        lines.pop()
    failed = [
        key
        for i, (key, (_, answer)) in enumerate(checks.items())
        if i >= len(lines) or lines[i] != answer.encode()
    ]
    if len(lines) > len(checks):
        failed.append("extra_output")
    if proc.returncode:
        failed.append("execution")
    result = dict(
        passed=not failed,
        visible=not proc.returncode
        and not {"incident", "smoke", "extra_output"}.intersection(failed),
        exit=proc.returncode,
        failed=failed,
        stderr=proc.stderr.decode(errors="replace")[:2000] if proc.returncode else "",
    )
    if set(checks) == {"incident", "smoke"}:
        result["actual"] = [line[:500].decode(errors="replace") for line in lines[:2]]
    return result


def grade(task, code, visible=False):
    return evaluate(task, code, issue(task).tests(visible))


def audit(task):
    spec = issue(task)
    prefix = task.rsplit("-", 1)[0]
    partial = source(prefix + "-partial")
    if partial != source(prefix + "-misled"):
        raise ValueError("Mismatched diagnostic pair")
    counts = {}
    for state, expected in [
        ("original", {"incident"}),
        ("partial", {"edge"}),
        ("regressed", {"preserve"}),
        ("reference", set()),
    ]:
        code = (
            source(prefix + "-" + state) if state != "reference" else source(task, True)
        )
        result = grade(task, code)
        failed = set(result["failed"])
        if state == "original":
            failed.discard("edge")
        named = {f for f in failed if not f.startswith("generated")}
        if result["exit"] or named != expected or (state == "reference" and failed):
            raise RuntimeError(
                (prefix, state, named, sorted(failed)[:6], result["stderr"])
            )
        if state != "reference" and not any(k.startswith("generated") for k in failed):
            raise RuntimeError(f"{prefix} {state} escaped all generated sessions")
        counts[state] = len(result["failed"])
    return dict(issue=prefix, sessions=len(spec.tests()), failures=counts)


def audit_all():
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from suite import tasks

    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(audit, t) for t in tasks() if t.endswith("-original")]
        for job in as_completed(jobs):
            yield job.result()


if __name__ == "__main__":
    for row in audit_all():
        print(row, flush=True)
