import unittest

from pilot.local import SITES, edit, prompt, site
from suite import source


class LocalizedRepairTest(unittest.TestCase):
    def test_identical_code_and_distinct_handoffs(self):
        for prefix in SITES:
            a, b = prefix + "-partial", prefix + "-misled"
            self.assertEqual(site(a), site(b))
            self.assertEqual(edit(a, site(a)), source(a))
            self.assertNotEqual(prompt(a), prompt(b))

    def test_reference_is_reachable_in_one_line(self):
        for prefix in SITES:
            task = prefix + "-partial"
            original = source(task).splitlines()
            repaired = source(task, True).splitlines()
            replacement = repaired[original.index(site(task))]
            self.assertEqual(edit(task, replacement), source(task, True))

    def test_incomplete_archive(self):
        from pilot.score import validate

        with self.assertRaises(ValueError):
            validate([])

    def test_frozen_prompts(self):
        import hashlib

        prompts = "".join(
            prompt(f"{p}-{s}") for p in SITES for s in ("partial", "misled")
        )
        self.assertEqual(
            hashlib.sha256(prompts.encode()).hexdigest(),
            "440c4cfe452eb473e507e17f25599bec261e23815255e94f08b5ec54d0544d8d",
        )
