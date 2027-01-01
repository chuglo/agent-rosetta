import unittest

from support import observation, tracked
from upstream import drift


def compare(baseline=("/a", "/b"), reviewed="1.0.0", **kwargs):
    return drift.compare_harness(tracked(reviewed), list(baseline), observation(**kwargs))


class Drift(unittest.TestCase):
    def test_no_change(self):
        entry = compare()
        self.assertFalse(drift.has_drift(entry))
        self.assertIs(entry["products"][0]["behind"], False)

    def test_new_version_and_commands(self):
        entry = compare(version="1.0.1", commands=("/a", "/c"))
        self.assertTrue(drift.has_drift(entry))
        self.assertIs(entry["products"][0]["behind"], True)
        self.assertEqual((entry["newCommands"], entry["removedCommands"]), (["/c"], ["/b"]))

    def test_failed_version_check_is_unknown_not_current(self):
        entry = compare(version=None)
        self.assertIsNone(entry["products"][0]["behind"])
        self.assertEqual(drift.errors(entry), ["offline"])
        self.assertFalse(drift.has_drift(entry))

    def test_rollback_is_an_error_not_current(self):
        entry = compare(version="0.9.0")
        self.assertIsNone(entry["products"][0]["behind"])
        self.assertIn("0.9.0 is older than", drift.errors(entry)[0])

    def test_failed_command_source_reports_no_removals(self):
        entry = compare(commands=("/a", "/c"), commands_error="one source offline")
        self.assertEqual((entry["newCommands"], entry["removedCommands"]), (["/c"], []))

    def test_fingerprint_follows_the_drift_only(self):
        first = drift.fingerprint(compare(version="1.0.1"))
        self.assertEqual(first, drift.fingerprint(compare(version="1.0.1")))
        self.assertNotEqual(first, drift.fingerprint(compare(version="1.0.2")))


if __name__ == "__main__":
    unittest.main()
