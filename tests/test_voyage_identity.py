import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from scripts import voyage_identity

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
MAY = ("2026-05-01", "2026-05-05")
JUNE = ("2026-06-02", "2026-06-04")


def snapshot(root):
    return {p.relative_to(root): (p.lstat().st_mtime_ns,
                                 p.readlink() if p.is_symlink() else p.read_bytes() if p.is_file() else None)
            for p in root.rglob("*")}


class VoyageIdentityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.first = self.project("a", MAY)
        self.second = self.project("b", JUNE)

    def project(self, folder, dates=None):
        path = self.root / folder
        path.mkdir()
        record = {"name": "Même titre", "version": 3,
                  "method": "tourisme-etude-historico-geographique"}
        if dates:
            record.update(case_id=str(uuid4()), destination="Lille", stay=dates)
        (path / "project.json").write_text(json.dumps(record))
        return record.get("case_id")

    def cli(self, name, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / name), *args],
                              capture_output=True, text=True)

    def check(self, status, *args):
        before = snapshot(self.root)
        proc = self.cli("voyage_identity.py", "--inventory", self.root, *args)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(proc.returncode, 0 if status in ("new", "resume", "inventory") else 2,
                         proc.stderr)
        self.assertTrue(proc.stdout, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], status, result)
        return result

    def test_inventory_and_candidates_are_not_resume(self):
        rows = self.check("inventory", "--list")["candidates"]
        self.assertEqual([r["case_id"] for r in rows], [self.first, self.second])
        self.check("ambiguous", "--destination", "LILLE")
        result = self.check("needs_identity", "--destination", "lille", "--stay", *JUNE)
        self.assertEqual([r["case_id"] for r in result["candidates"]], [self.second])
        self.check("needs_identity", "--folder", "b")
        self.check("needs_identity", "--case-id", str(uuid4()))

    def test_exact_id_survives_move_but_not_conflicting_filters(self):
        (self.root / "b").rename(self.root / "moved")
        result = self.check("resume", "--case-id", self.second)
        self.assertEqual(Path(result["project"]), self.root / "moved")
        self.check("needs_identity", "--case-id", self.second, "--folder", "a")
        self.check("needs_identity", "--case-id", self.second, "--stay", *MAY)

    def test_duplicate_uuid_cannot_be_hidden_by_folder(self):
        shutil.copytree(self.root / "b", self.root / "copy")
        self.check("ambiguous", "--case-id", self.second, "--folder", "b")

    def test_new_requires_explicit_free_target_and_complete_dates(self):
        self.check("needs_identity", "--new", "c", "--destination", "Paris")
        args = ("--destination", "Paris", "--stay", *MAY)
        self.check("new", "--new", "c", *args)
        self.check("blocked", "--new", "b", *args)
        self.check("blocked", "--new", "../elsewhere", *args)
        self.check("needs_identity", "--new", "c", "--destination", "Lille",
                   "--stay", MAY[1], "2026-05-09")
        self.check("blocked", "--new", "c", "--destination", "Lille", "--stay", *reversed(MAY))

    def test_legacy_is_not_identified_or_assumed_distinct(self):
        self.project("legacy")
        self.check("needs_identity", "--folder", "legacy")
        self.check("needs_identity", "--new", "c", "--destination", "Paris", "--stay", *MAY)

    def test_bad_inventory_prevents_partial_results_and_creation(self):
        bad = self.root / "z"
        bad.mkdir()
        for data in (None, "{", "[]", '{"name":"X","name":"Y"}'):
            with self.subTest(data=data):
                if data:
                    (bad / "project.json").write_text(data)
                self.check("blocked", "--case-id", self.first)
                self.check("blocked", "--new", "c", "--destination", "Paris", "--stay", *MAY)

    def test_linked_folder_and_metadata_are_rejected(self):
        (self.root / "linked").symlink_to(self.root / "a", target_is_directory=True)
        self.check("blocked", "--case-id", self.first)
        (self.root / "linked").unlink()
        meta = self.root / "b" / "project.json"
        meta.rename(meta.with_suffix(".old"))
        meta.symlink_to(meta.with_suffix(".old"))
        self.check("blocked", "--case-id", self.first)

    def test_inaccessible_sibling_blocks_even_a_known_id(self):
        before = snapshot(self.root)
        with patch.object(Path, "read_text", side_effect=PermissionError("access denied")):
            with self.assertRaises(PermissionError):
                voyage_identity.resolve(self.root, case_id=self.first)
        self.assertEqual(snapshot(self.root), before)
        proc = self.cli("voyage_identity.py", "--inventory", self.root / "absent", "--list")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["status"], "blocked")
        self.assertEqual(snapshot(self.root), before)

    def test_invalid_or_incomplete_identity_is_not_legacy(self):
        self.check("blocked", "--case-id", "run-id")
        path = self.root / "b" / "project.json"
        data = json.loads(path.read_text())
        del data["stay"]
        path.write_text(json.dumps(data))
        self.check("blocked", "--case-id", self.first)

    def test_new_project_checks_before_writing_and_can_be_resumed(self):
        target = self.root / "c"
        args = ("--name", "Même titre", "--output", target, "--destination", "Lille", "--stay")
        before = snapshot(self.root)
        refused = self.cli("new_project.py", *args, *MAY)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(snapshot(self.root), before)
        proc = self.cli("new_project.py", *args, "2026-08-01", "2026-08-02")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        identity = json.loads((target / "project.json").read_text())["case_id"]
        self.assertEqual(UUID(identity).version, 4)
        self.check("resume", "--case-id", identity)
        before = snapshot(self.root)
        self.assertNotEqual(self.cli("new_project.py", *args, *JUNE).returncode, 0)
        self.assertEqual(snapshot(self.root), before)

    def test_legacy_creator_refuses_linked_parent(self):
        link = self.root / "alias"
        link.symlink_to(self.root / "b", target_is_directory=True)
        before = snapshot(self.root)
        self.assertNotEqual(self.cli("new_project.py", "--name", "X", "--output", link / "c").returncode, 0)
        self.assertEqual(snapshot(self.root), before)

    def test_uncreated_prefix_does_not_conceal_a_link(self):
        (self.root / "alias").symlink_to(self.root / "b", target_is_directory=True)
        before = snapshot(self.root)
        target = self.root / "absent" / ".." / "alias" / "c"
        self.assertNotEqual(self.cli("new_project.py", "--name", "X", "--output", target).returncode, 0)
        self.assertEqual(snapshot(self.root), before)

    def test_repeated_selectors_or_targets_are_rejected(self):
        before = snapshot(self.root)
        proc = self.cli("voyage_identity.py", "--inventory", self.root,
                        "--case-id", self.first, "--case-id", self.second)
        self.assertEqual(proc.returncode, 2)
        proc = self.cli("new_project.py", "--name", "X", "--output", self.root / "a",
                        "--output", self.root / "new")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(snapshot(self.root), before)

    def test_interruption_never_advertises_an_incomplete_case(self):
        # A standalone script with no templates simulates an unavailable dependency.
        with tempfile.TemporaryDirectory() as tmp:
            scripts = Path(tmp) / "scripts"
            scripts.mkdir()
            for name in ("new_project.py", "voyage_identity.py"):
                shutil.copyfile(SCRIPTS / name, scripts / name)
            target = self.root / "c"
            proc = self.cli(scripts / "new_project.py", "--name", "X", "--output", target,
                            "--destination", "Paris", "--stay", *MAY)
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse((target / "project.json").exists())

    def test_missing_prefix_must_not_hide_an_existing_target(self):
        before = snapshot(self.root)
        target = self.root / "absent" / ".." / "b"
        self.assertNotEqual(self.cli("new_project.py", "--name", "X", "--output", target).returncode, 0)
        self.assertEqual(snapshot(self.root), before)

    def test_equivalent_unicode_destinations_collide(self):
        path = self.root / "b" / "project.json"
        data = json.loads(path.read_text())
        data["destination"] = "Liège"
        path.write_text(json.dumps(data))
        self.check("needs_identity", "--new", "c", "--destination", "LIE\u0300GE", "--stay", *JUNE)
