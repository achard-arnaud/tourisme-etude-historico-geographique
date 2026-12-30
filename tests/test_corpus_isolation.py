from concurrent.futures import ThreadPoolExecutor
import contextlib
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.check_test_isolation import checked_run
from tests.corpus_fixture import isolated_repo


def fingerprints(project):
    return {path.relative_to(project): hashlib.sha256(path.read_bytes()).digest()
            for path in project.rglob("*") if path.is_file()}


class CorpusIsolationTests(unittest.TestCase):
    def test_parallel_preflights_keep_neighbours_intact_even_on_failure(self):
        pre = Path("examples/sri_lanka_pre_1948")
        post = Path("examples/sri_lanka_post_1948")

        def preflight(root, project):
            return subprocess.run(
                [sys.executable, "scripts/qa_composition_pipeline.py", str(project)],
                cwd=root, text=True, capture_output=True,
            )

        with isolated_repo() as left, isolated_repo() as right:
            untouched = (left / post, right / pre)
            before = [fingerprints(p) for p in untouched]
            # Fail only the last write, after the scaffold has been generated.
            output = left / pre / "09_output"
            scaffold = output / "story_scaffold.json"
            scaffold.write_bytes(b"{}")
            plan = output / "reader_plan.json"
            plan.rename(output / "original-plan.json")
            plan.mkdir()
            with ThreadPoolExecutor(max_workers=2) as pool:
                failure = pool.submit(preflight, left, pre)
                success = pool.submit(preflight, right, post)
            self.assertNotEqual(0, failure.result().returncode)
            self.assertIn("reader_plan.json", failure.result().stderr)
            self.assertNotEqual(b"{}", scaffold.read_bytes())
            self.assertEqual(0, success.result().returncode, success.result().stderr)
            self.assertEqual(before, [fingerprints(p) for p in untouched])

    def test_interruption_discards_partial_output_without_touching_source(self):
        report = Path("examples/sri_lanka_pre_1948/09_output/report.md")
        source = Path(__file__).resolve().parents[1] / report
        before = source.read_bytes()
        with self.assertRaises(KeyboardInterrupt):
            with isolated_repo() as repo:
                (repo / report).write_bytes(b"partial output")
                raise KeyboardInterrupt
        self.assertFalse(repo.exists())
        self.assertEqual(before, source.read_bytes())

    def test_fixture_refuses_links_outside_the_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").touch()
            (root / "SKILL.md").touch()
            (root / "scripts").mkdir()
            (root / "scripts/link").symlink_to(root / "README.md")
            with patch("tests.corpus_fixture.ROOT", root.resolve()):
                with self.assertRaisesRegex(ValueError, "linked fixture input"):
                    with isolated_repo():
                        self.fail("A symlink was followed")


@unittest.skipUnless(shutil.which("git"), "The integrity check needs Git")
class TestIntegrityCheck(unittest.TestCase):
    def setUp(self):
        # A Git hook can export the caller's index or worktree even across cwd.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        git_env = patch.dict(os.environ, env, clear=True)
        git_env.start()
        self.addCleanup(git_env.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "examples").mkdir()
        self.report = self.root / "examples/notes.md"
        self.report.write_text("original", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "examples"], cwd=self.root, check=True)
        self.report.write_text("local edits", encoding="utf-8")

    def run_child(self, code):
        self.log = io.StringIO()
        with contextlib.redirect_stderr(self.log):
            return checked_run(self.root, [sys.executable, "-c", code])

    def test_existing_edits_are_preserved_and_test_errors_propagate(self):
        self.assertEqual(0, self.run_child("pass"))
        self.assertEqual(7, self.run_child("raise SystemExit(7)"))
        self.assertEqual("local edits", self.report.read_text(encoding="utf-8"))

    def test_passing_command_cannot_hide_a_rewrite_or_new_file(self):
        for path in ("examples/notes.md", "examples/new.md"):
            with self.subTest(path=path):
                result = self.run_child(f"from pathlib import Path; Path({path!r}).write_bytes(b'changed')")
                self.assertNotEqual(0, result)
                self.assertIn(path, self.log.getvalue())

    def test_missing_file_reported_even_on_failure(self):
        result = self.run_child(
            "from pathlib import Path; Path('examples/notes.md').rename('saved'); raise SystemExit(8)"
        )
        self.assertEqual(8, result)
        self.assertIn("examples/notes.md", self.log.getvalue())


if __name__ == "__main__":
    unittest.main()
