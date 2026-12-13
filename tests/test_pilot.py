import json
import unittest
from collections import Counter
from pathlib import Path
from charts import pilot_report, chart
from pilot.calibrate import calibration
from suite import LANG, ISSUES, STATES, ROOT


class PilotTest(unittest.TestCase):
    def test_recorded_samples(self):
        result = pilot_report()
        self.assertEqual(len(result), 4)
        self.assertEqual(len(list(calibration())), 60)
        for model, scores in result.items():
            self.assertLessEqual(scores["pass@1"], scores["pass@5"])
            self.assertIn(model, chart(result, True))

    def test_balanced_options(self):
        for url in (ROOT / "pilot/models.txt").read_text().splitlines():
            rows = json.loads((ROOT / "pilot" / (Path(url).stem + ".json")).read_text())
            for scenario in ISSUES:
                group = [r for r in rows if r["task"].endswith(scenario + "-clean")]
                self.assertEqual(len(group), len(LANG))
                for pos in range(5):
                    self.assertEqual(
                        Counter(r["choices"][pos] for r in group),
                        Counter(STATES.keys()),
                    )
            for i in range(0, 60, 4):
                self.assertTrue(
                    all(r["choices"] == rows[i]["choices"] for r in rows[i : i + 4])
                )
