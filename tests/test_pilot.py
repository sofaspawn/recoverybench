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

    def test_reference_is_reachable_in_one_line(self):
        for prefix in SITES:
            task=prefix+"-partial"
            original=source(task).splitlines()
            repaired=source(task,True).splitlines()
            replacement=repaired[original.index(site(task))]
            self.assertEqual(edit(task,replacement),source(task,True))
