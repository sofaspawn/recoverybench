import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from analysis import pass_at, report, summarize
from experiment import parse, replay, run
from grading import grade
from human import assign
from overlap import scan
from suite import LANG, packet, tasks, source, oracle


class SuiteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_oracles(self):
        self.assertEqual(oracle("ledger", "1 3 11 2 3 2 1 3 12 1 3 1"), "10 12 0 0")
        self.assertEqual(oracle("leases", "1 4 6 2 4 6 2 4 5"), "1 0 1")
        self.assertEqual(oracle("rooms", "1 1 2 1 2 4 1 1 4 2 1 1"), "1 1 0 2")

    def test_blind(self):
        self.assertEqual(len(set(tasks())), 60)
        for task in tasks():
            self.assertNotIn("@", source(task))
            self.assertEqual(len(packet(task)), 3)
            self.assertNotEqual(source(task), source(task, True))
        self.assertEqual(scan()["duplicates"], [])
        (self.folder / "copy.py").write_text(source(tasks()[0]))
        self.assertEqual(scan(self.folder)["matches"][0]["jaccard"], 1)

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
                task="python-rooms-" + state,
                complete=True,
                result=dict(passed=state == "clean", visible=True, failed=[]),
            )
            for state in ("clean", "partial")
            for _ in range(5)
        ]
        summary = summarize(rows)
        self.assertEqual(summary["pass@5"], 0.5)
        self.assertEqual(summary["paired_delta"]["partial"]["delta"], -1)
        self.assertEqual(summary["false_completion"], 0.5)

    def test_reserved_exit(self):
        result = grade(tasks()[0], "raise SystemExit(125)")
        self.assertIn("execution", result["failed"])

    def test_resume_and_replay(self):
        task = "python-rooms-partial"

        def response(code):
            text = json.dumps(dict(source=code, complete=True, confidence=0.9))
            return {"choices": [{"message": {"content": text}}]}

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
            self.assertIn('"passed": true', feedback)
        self.assertTrue(replay(self.folder / "0" / task / "0")["passed"])
        self.assertEqual(report(self.folder)["fixture"]["pass@1"], 1)
