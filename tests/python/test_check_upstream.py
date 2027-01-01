import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import observation
import check_upstream
from upstream import observe


class Killed(BaseException):
    """Stands in for the step being stopped while a source hangs."""


class Progress(unittest.TestCase):
    def test_finished_harnesses_survive_a_kill(self):
        seen = []

        def observe_harness(tracked):
            if len(seen) == 2:
                raise Killed
            seen.append(tracked)
            result = observation(version=None)
            result["commandsError"] = "offline"
            return result

        with tempfile.TemporaryDirectory() as folder:
            out, reports, output = (Path(folder) / name for name in ("up.json", "rep.json", "output"))
            with (
                mock.patch.object(observe, "observe_harness", observe_harness),
                mock.patch("sys.argv", ["check", "--out", str(out), "--reports", str(reports)]),
                mock.patch.dict(os.environ, {"GITHUB_OUTPUT": str(output)}),
                mock.patch("builtins.print"),
                self.assertRaises(Killed),
            ):
                check_upstream.main()
            self.assertEqual(len(json.loads(out.read_text())["harnesses"]), 2)
            self.assertEqual(len(json.loads(reports.read_text())), 2)
            self.assertFalse(output.exists() and "failed=false" in output.read_text())


if __name__ == "__main__":
    unittest.main()
