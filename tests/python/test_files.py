import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from support import ROOT
import assemble_site
import catalog_files
import validate_data


class DataFolder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name) / "data"
        self.data.mkdir()
        for name in catalog_files.FILES:
            shutil.copy(ROOT / "data" / f"{name}.json", self.data)

    def errors(self):
        return "\n".join(validate_data.load_all(self.data)[1])

    def git(self, *args):
        subprocess.run(["git", "-C", self.data, *args], check=True, capture_output=True)

    def test_clean_folder(self):
        self.assertEqual(self.errors(), "")

    def test_json_that_browsers_read_differently(self):
        for text in ('{"a": NaN}', '{"a": -Infinity}', '{"a": 1e999}', '{"a": 1, "a": 2}', '[{"b": 1, "b": 1}]', "[" * 200_000):
            with self.subTest(text[:20]):
                (self.data / "nuances.json").write_text(text)
                self.assertIn("nuances.json", self.errors())

    def test_unexpected_files(self):
        for name in ("evil.html", "extra.json", ".hidden"):
            with self.subTest(name):
                (self.data / name).write_text("x")
                self.assertIn(name, self.errors())
                (self.data / name).unlink()
        (self.data / "folder").mkdir()
        self.assertIn("folder", self.errors())

    def test_symlink_in_place_of_a_file(self):
        (self.data / "nuances.json").unlink()
        (self.data / "nuances.json").symlink_to(ROOT / "data" / "nuances.json")
        self.assertIn("nuances.json", self.errors())

    def test_upstream_json_may_exist_but_not_be_committed(self):
        subprocess.run(["git", "init", self.data.parent], check=True, capture_output=True)
        (self.data / "upstream.json").write_text("{}")
        self.assertEqual(self.errors(), "")
        self.git("add", "-f", "upstream.json")
        self.assertIn("upstream.json", self.errors())


class Assembly(unittest.TestCase):
    def test_only_known_files_and_the_given_upstream(self):
        with tempfile.TemporaryDirectory() as folder:
            out, upstream = Path(folder) / "site", Path(folder) / "fresh.json"
            assemble_site.assemble(out, upstream)
            expected = {f"{name}.json" for name in catalog_files.FILES}
            self.assertEqual({p.name for p in (out / "data").iterdir()}, expected)
            self.assertTrue((out / "index.html").exists() and (out / "js" / "app.js").exists())
            shutil.rmtree(out)
            upstream.write_text("{}")
            assemble_site.assemble(out, upstream)
            self.assertEqual({p.name for p in (out / "data").iterdir()}, expected | {"upstream.json"})


class Writing(unittest.TestCase):
    def test_failed_write_leaves_the_old_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "x.json"
            catalog_files.write(path, {"a": 1})
            with self.assertRaises(UnicodeEncodeError):
                catalog_files.write(path, {"a": "\ud800"})
            self.assertEqual(path.read_text(), '{\n  "a": 1\n}\n')
            self.assertEqual([p.name for p in Path(folder).iterdir()], ["x.json"])


if __name__ == "__main__":
    unittest.main()
