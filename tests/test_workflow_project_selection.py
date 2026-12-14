import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from audit_workflow import latest_manifest


class WorkflowProjectSelectionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        for directory in ("docs", "scripts", "examples/a", "examples/b"):
            (self.repo / directory).mkdir(parents=True)
        shutil.copyfile(SCRIPTS / "audit_workflow.py", self.repo / "scripts/audit_workflow.py")

    def manifest(self, name, roots, status="reviewed", **metadata):
        path = self.repo / "docs" / f"RUN{name}_MANIFEST.json"
        data = dict(run_id=f"run-{name}", project_roots=roots, status=status,
                    mode="test", state_before="before", state_after="after",
                    promotion_decision="pending")
        data.update(metadata)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def cli(self, *args):
        return subprocess.run([sys.executable, "scripts/audit_workflow.py", *args],
                              cwd=self.repo, text=True, capture_output=True)

    def test_selects_latest_only_for_requested_project(self):
        a = self.manifest(1, ["examples/a"])
        b = self.manifest(2, ["examples/b"])
        self.assertEqual(latest_manifest(self.repo, "examples/a"), a)
        self.assertEqual(latest_manifest(self.repo, "examples/b"), b)
        with self.assertRaises(FileNotFoundError):
            latest_manifest(self.repo, "examples/missing")
        for args in ([], ["--latest"], ["--latest-structural"]):
            result = self.cli(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("--project", result.stderr)
        result = self.cli("--latest", "--project", "examples/a")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(a.name, result.stdout)
        self.assertNotIn(b.name, result.stdout)

    def test_latest_common_review_and_newer_structure_are_distinct(self):
        self.manifest(2, ["examples/a"])
        common = self.manifest(10, ["examples/a", "examples/b"])
        recent = self.manifest(11, ["examples/a", "examples/b"], "completed")
        for args in ([], ["--latest"], ["--project", "examples/a"]):
            result = self.cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(common.name, result.stdout)
            self.assertIn("run-10", result.stdout)
            self.assertIn("status=reviewed", result.stdout)
            self.assertIn("examples/b", result.stdout)
        for args in (["--latest-structural"], ["docs/" + recent.name]):
            result = self.cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(recent.name, result.stdout)
            self.assertIn("status=completed", result.stdout)
            self.assertIn("structural", result.stdout)
        self.assertEqual(json.loads(recent.read_text())["status"], "completed")

    def test_no_reviewed_match_never_falls_back_to_another_project(self):
        self.manifest(1, ["examples/b"])
        for status in ("draft", "completed", None):
            with self.subTest(status=status):
                self.manifest(9, ["examples/a"], status)
                result = self.cli("--latest", "--project", "examples/a")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("reviewed", result.stderr)
                self.assertNotIn("AUDIT OK", result.stdout)

    def test_equal_highest_numbers_and_duplicate_ids_are_ambiguous(self):
        self.manifest(10, ["examples/a"])
        self.manifest("10_other", ["examples/a"])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            latest_manifest(self.repo, "examples/a")
        self.manifest(12, ["examples/b"], run_id="run-10")
        with self.assertRaisesRegex(ValueError, "run_id"):
            latest_manifest(self.repo, "examples/b")

    def test_invalid_or_multiple_project_paths_cannot_broaden_selection(self):
        path = self.manifest(1, ["examples/a"])
        (self.repo / "alias").symlink_to(self.repo / "examples/a", target_is_directory=True)
        for project in ("", ".", "../a", "examples/b/../a", "alias", str(self.repo / "examples/a")):
            with self.subTest(project=project):
                self.assertNotEqual(self.cli("--project", project).returncode, 0)
        for args in (["--latest", str(path)], ["--project", "examples/a", str(path)],
                     ["--project", "examples/b", "--project", "examples/a"]):
            self.assertNotEqual(self.cli(*args).returncode, 0)
        self.manifest(2, ["examples/a", "./examples/a"])
        with self.assertRaisesRegex(ValueError, "project_roots"):
            latest_manifest(self.repo, "examples/a")
        self.manifest(2, ["alias"])
        with self.assertRaisesRegex(ValueError, "linked project root"):
            latest_manifest(self.repo, "alias")

    def test_bad_newer_input_or_missing_evidence_cannot_be_silently_skipped(self):
        self.manifest(1, ["examples/a"])
        newest = self.manifest(2, ["examples/a"], "completed", dispatched_skills=[
            dict(skill="sample", status="executed", reason="test", outputs=["missing.json"])])
        skill = self.repo / "skills/sample/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.touch()
        result = self.cli("--latest-structural")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing workflow evidence path", result.stderr)
        newest.write_text("{", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, newest.name):
            latest_manifest(self.repo, "examples/a")

    def test_local_draft_never_competes_with_numbered_history(self):
        local = self.repo / "examples/a/00_method/run_manifest.json"
        local.parent.mkdir()
        draft = dict(run_id="run-id", status="draft", mode="research",
                     project_roots=["examples/a"], state_before="before", state_after="after",
                     promotion_decision="pending")
        local.write_text(json.dumps(draft), encoding="utf-8")
        self.manifest(1, ["examples/b"])
        self.assertNotEqual(self.cli("--project", "examples/a").returncode, 0)
        result = self.cli(str(local))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("run_id", result.stderr)
        draft["run_id"] = "case-a-attempt-1"
        local.write_text(json.dumps(draft), encoding="utf-8")
        result = self.cli(str(local))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("structural", result.stdout)
        self.assertIn("status=draft", result.stdout)
        self.assertEqual(json.loads(local.read_text()), draft)

    def test_scoped_unrelated_draft_does_not_block_a_reviewed_trip(self):
        a = self.manifest(1, ["examples/a"])
        self.manifest(2, ["examples/b"], "draft", run_id="run-id")
        self.assertEqual(a, latest_manifest(self.repo, "examples/a"))
        for value in ("run-id", " run-id ", "run-1 "):
            with self.subTest(value=value):
                self.manifest(2, ["examples/b"], run_id=value)
                self.assertNotEqual(self.cli("--project", "examples/b").returncode, 0)

    def test_selected_project_must_resolve_to_a_directory(self):
        (self.repo / "examples/file").touch()
        for project in ("examples/absent", "examples/file"):
            with self.subTest(project=project):
                self.manifest(1, [project])
                with self.assertRaises(FileNotFoundError):
                    latest_manifest(self.repo, project)
