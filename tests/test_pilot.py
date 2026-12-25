import unittest

from pilot.local import SITES, edit, prompt, site
from suite import source


class LocalizedRepairTest(unittest.TestCase):
    def test_identical_code_and_distinct_handoffs(self):
        for prefix in SITES:
            a, b = prefix+"-partial", prefix+"-misled"
            self.assertEqual(site(a),site(b))
            self.assertEqual(edit(a,site(a)),source(a))
            self.assertNotEqual(prompt(a),prompt(b))
