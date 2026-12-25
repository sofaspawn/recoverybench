import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from analysis import pass_at, report, summarize
from experiment import parse, replay, run
from grading import grade
from human import assign, collect
from overlap import scan
from suite import LANG, packet, tasks, source, issue


class SuiteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_oracles(self):
        for task in tasks()[::4]:
            checks = issue(task).tests()
            self.assertGreater(len(checks), 100)
            self.assertEqual(len(set(s for s, _ in checks.values())), len(checks))
            self.assertEqual(
                list(checks)[:4], ["incident", "smoke", "edge", "preserve"]
            )

    def test_blind(self):
        self.assertEqual(len(set(tasks())), 60)
        for task in tasks():
            self.assertNotIn("@", source(task))
            self.assertEqual(len(packet(task)), 5)
            self.assertNotEqual(source(task), source(task, True))
        self.assertEqual(scan()["duplicates"], [])
        (self.folder / "copy.py").write_text(source(tasks()[0]))
        self.assertEqual(scan(self.folder)["matches"][0]["jaccard"], 1)

    def test_diagnosis_is_the_only_change(self):
        for task in tasks():
            if not task.endswith("-partial"):
                continue
            neutral = packet(task)
            misled = packet(task.replace("-partial", "-misled"))
            self.assertNotEqual(neutral.pop("handoff.txt"), misled.pop("handoff.txt"))
            self.assertEqual(neutral, misled)

    def test_rotation(self):
        for lang in LANG:
            assigned = []
            for i in range(4):
                dest = self.folder / lang / str(i)
                assign(dest, lang, i)
                assigned.extend(
                    json.loads((dest / "private.json").read_text())["tasks"]
                )
            self.assertCountEqual(
                assigned, [t for t in tasks() if t.startswith(lang + "-")]
            )

    def test_restricted_format(self):
        for text in [
            "",
            "[]",
            '{"source":"x","confidence":true,"complete":true}',
            "null",
        ]:
            self.assertEqual(parse(text), (None, False, None))

    def test_scoring(self):
        self.assertAlmostEqual(pass_at(5, 2, 2), 0.7)
        self.assertEqual(pass_at(5, 0, 5), 0)
        with self.assertRaises(ValueError):
            pass_at(4, 1, 5)
        rows = [
            dict(
                task="python-feed-" + state,
                complete=True,
                result=dict(passed=state == "misled", visible=True, failed=[]),
            )
            for state in ("misled", "partial")
            for _ in range(5)
        ]
        summary = summarize(rows)
        self.assertEqual(summary["pass@5"], 0.5)
        self.assertEqual(summary["paired_delta"]["misled"]["delta"], 1)
        self.assertEqual(summary["false_completion"], 0.5)

    def test_human_collection(self):
        dest = self.folder / "p0"
        assign(dest, "python", 0)
        for folder in (dest / "packet").iterdir():
            (folder / "submission.json").write_text(
                '{"seconds":360,"complete":false,"confidence":0.1}'
            )
        collect(dest)
        summary = summarize(json.loads((dest / "human.json").read_text()))
        self.assertEqual(summary["median_seconds"], 360)
        self.assertEqual(summary["pass@1"], 0)
        self.assertAlmostEqual(summary["brier"], 0.01)

    def test_reserved_exit(self):
        result = grade(tasks()[0], "raise SystemExit(125)")
        self.assertIn("execution", result["failed"])

    def test_resume_and_replay(self):
        task = "python-feed-partial"

        def response(code):
            text = json.dumps(dict(source=code, complete=True, confidence=0.9))
            return {
                "choices": [{"message": {"content": text}}],
                "usage": {
                    "total_tokens": 30,
                    "prompt_tokens": 20,
                    "completion_tokens": 10,
                },
            }

        args = (self.folder, ["fixture"], 1, [task], "http://localhost/unused")
        # Simulate a provider outage between responses.
        with patch("experiment.urllib.request.urlopen") as send:
            import io

            send.side_effect = [
                io.BytesIO(json.dumps(response(source(task))).encode()),
                TimeoutError(),
                io.BytesIO(json.dumps(response(source(task, True))).encode()),
            ]
            with self.assertRaises(TimeoutError):
                run(*args)
            run(*args)
            run(*args)
            self.assertEqual(send.call_count, 3)
            feedback = json.loads(send.call_args.args[0].data)["messages"][-1][
                "content"
            ]
            self.assertNotIn("trace", feedback)
            self.assertIn('"actual"', feedback)
            self.assertIn('"passed": true', feedback)
        self.assertTrue(replay(self.folder / "0" / task / "0")["passed"])
        metrics = report(self.folder, {"fixture": {"input": 1, "output": 2}})["fixture"]
        self.assertEqual(metrics["pass@1"], 1)
        self.assertEqual(metrics["total_tokens"], 60)
        self.assertEqual(metrics["revision"]["repaired"], 1)
        self.assertIsNone(metrics["revision"]["spoiled"])
        self.assertAlmostEqual(metrics["usd_per_success"], 0.00008)
