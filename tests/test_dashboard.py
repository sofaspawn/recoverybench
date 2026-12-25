import unittest

from dashboard import DOCS, bundle, data_script, snapshot


class DashboardTest(unittest.TestCase):
    def test_published_snapshot(self):
        self.assertEqual((DOCS / "data.js").read_text(), data_script())
        data = snapshot()
        self.assertEqual(len(data["issues"]), 15)
        self.assertEqual(sum(bool(x["original"]) for x in data["issues"]), 5)
        self.assertEqual(sum(len(m["rows"]) for m in data["models"]), 250)

    def test_offline_document(self):
        document = bundle()
        self.assertIn(data_script(), document)
        for dependency in ('<script src=', '<img src=', 'rel="stylesheet"'):
            self.assertNotIn(dependency, document)

    def test_only_starting_code_is_exported(self):
        from suite import source

        for issue in snapshot()["issues"]:
            self.assertEqual(set(issue["starts"]), {"original", "partial", "regressed"})
            for state, code in issue["starts"].items():
                self.assertEqual(code, source(issue["id"] + "-" + state))
