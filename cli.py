import argparse
import json
from pathlib import Path
import subprocess
import sys

from charts import chart, pilot_report
from analysis import report, summarize
from experiment import replay, run
from grading import grade, audit_all
from human import assign, collect
from overlap import scan
from suite import ROOT, tasks, packet, source, LANG


def main():
    parser = argparse.ArgumentParser(description="RecoveryBench")
    sub = parser.add_subparsers(dest="cmd", required=True)
    codex = sub.add_parser("codex", help="Run a paired study with ChatGPT login")
    codex.add_argument("folder", type=Path)
    codex.add_argument("--model", default="codex-default")
    codex.add_argument("--attempts", type=int, default=1)
    codex.add_argument("--scope", choices=("demo", "pairs", "all"), default="demo")
    sub.add_parser("pilot-report").add_argument("--html", action="store_true")
    for label in (
        "list",
        "dashboard",
        "test",
        "audit",
        "pilot",
        "pilot-replay",
        "public-scan",
        "verify",
    ):
        sub.add_parser(label)
    for label in ("export", "grade", "reference"):
        p = sub.add_parser(label)
        p.add_argument("task", choices=tasks(), metavar="TASK")
        if label != "reference":
            p.add_argument("path", type=Path)
        if label == "grade":
            p.add_argument("--visible", action="store_true")
    sub.add_parser("scan").add_argument("corpus", type=Path, nargs="?")
    for label in ("report", "replay", "assign", "collect", "run", "humans"):
        p = sub.add_parser(label)
        p.add_argument("folder", type=Path)
        if label == "report":
            p.add_argument("--html", action="store_true")
            p.add_argument("--prices", type=Path)
        if label == "assign":
            p.add_argument("language", choices=LANG)
            p.add_argument("participant", type=int)
        if label == "run":
            p.add_argument("--endpoint", required=True)
            p.add_argument("--models", required=True, nargs="+")
            p.add_argument("--attempts", type=int, default=5)
            p.add_argument(
                "--tasks", nargs="+", choices=tasks(), metavar="TASK", default=tasks()
            )
    a = parser.parse_args()
    if a.cmd == "pilot-report":
        data = pilot_report()
        print(chart(data, pilot=True) if a.html else json.dumps(data, indent=2))
        return
    if a.cmd == "list":
        print(*tasks(), sep="\n")
    elif a.cmd == "test":
        return subprocess.call(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
        )
    elif a.cmd == "audit":
        controls = (ROOT / "evidence/controls.jsonl").read_text().splitlines()
        expected = {r["issue"]: r for r in map(json.loads, controls)}
        for row in audit_all():
            if row != expected.pop(row["issue"]):
                raise ValueError(f"Control results drifted for {row['issue']}")
            print(json.dumps(row), flush=True)
        if expected:
            raise ValueError(f"Missing issues: {sorted(expected)}")
    elif a.cmd == "export":
        a.path.mkdir(parents=True, exist_ok=False)
        for name, text in packet(a.task).items():
            (a.path / name).write_text(text)
    elif a.cmd == "reference":
        print(source(a.task, True), end="")
    elif a.cmd == "grade":
        result = grade(a.task, a.path.read_text(), a.visible)
        print(json.dumps(result, indent=2))
        return int(not result["passed"])
    elif a.cmd == "codex":
        from codex_runner import check_login, codex_request

        check_login()
        selected = tasks()
        if a.scope != "all":
            selected = [t for t in selected if t.endswith(("-partial", "-misled"))]
        if a.scope == "demo":
            selected = [t for t in selected if t.startswith("python-feed-")]
        print(f"Up to {2 * len(selected) * a.attempts} Codex calls using your ChatGPT allowance.")
        run(a.folder, [a.model], a.attempts, selected, "codex://chatgpt", call=codex_request)
    elif a.cmd == "run":
        run(a.folder, a.models, a.attempts, a.tasks, a.endpoint)
    elif a.cmd == "assign":
        assign(a.folder, a.language, a.participant)
    elif a.cmd == "collect":
        collect(a.folder)
    elif a.cmd == "humans":
        rows = [
            r
            for path in a.folder.rglob("human.json")
            for r in json.loads(path.read_text())
        ]
        if (
            not rows
            or len({(r["participant"], r["task"]) for r in rows}) != len(rows)
            or len({r["version"] for r in rows}) != 1
        ):
            parser.error("Need nonempty, unique, same-version human observations")
        print(json.dumps(summarize(rows), indent=2))
    else:
        data = (
            scan(a.corpus)
            if a.cmd == "scan"
            else report(
                a.folder, json.loads(a.prices.read_text()) if a.prices else None
            )
            if a.cmd == "report"
            else replay(a.folder)
        )
        print(chart(data) if getattr(a, "html", False) else json.dumps(data, indent=2))


if __name__ == "__main__":
    sys.exit(main())
