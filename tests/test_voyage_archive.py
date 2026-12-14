import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

from tests.test_voyage_identity import snapshot

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/voyage_archive.py"


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class ArchiveRehearsalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.inventory = self.root / "cases"
        self.store = self.root / "store"
        self.archive = self.root / "archive"
        self.restored = self.root / "restored"
        self.shared = self.store / "shared/source_register.json"
        put(self.shared, [{"id": "common"}])
        self.a, self.b = self.case("a"), self.case("b")

    def case(self, name):
        uid = str(uuid4())
        put(self.inventory / name / "project.json", {
            "method": "tourisme-etude-historico-geographique", "version": 3,
            "name": "Même titre", "destination": "Lille", "case_id": uid,
            "stay": ["2026-03-01", "2026-03-02"]})
        (self.inventory / name / "empty").mkdir()
        put(self.inventory / name / "unknown.json", {"owner": name})
        for run in ("r1", "r2"):
            put(self.store / "runs" / uid / run / "a1/receipt.json", {"case_id": uid})
        return uid

    def cli(self, mode, *, ok=True, pin=None, uid=None, target=None):
        args = [sys.executable, SCRIPT, mode, "--case-id", uid or self.a,
                "--archive", self.archive]
        args.extend(["--inventory", self.inventory, "--store", self.store])
        if mode != "pack":
            args.extend(["--restored", target or self.restored, "--sha256", pin or self.pin])
        before = snapshot(self.inventory), snapshot(self.store)
        all_before = snapshot(self.root)
        proc = subprocess.run(args, text=True, capture_output=True)
        self.assertEqual(before, (snapshot(self.inventory), snapshot(self.store)))
        if mode == "plan":
            self.assertEqual(snapshot(self.root), all_before)
        self.assertEqual(proc.returncode, 0 if ok else 2, proc.stdout + proc.stderr)
        self.assertTrue(proc.stdout, proc.stderr)
        data = json.loads(proc.stdout)
        if not ok:
            self.assertEqual(data["status"], "BLOCKED")
        elif mode == "pack":
            self.pin = data["sha256"]
        return data

    def test_round_trip_target_only_empty_directories_and_unknown_files(self):
        self.cli("pack")
        self.cli("restore")
        payload = self.restored / "data"
        self.assertEqual([p.name for p in (payload / "cases").iterdir()], ["a"])
        self.assertEqual([p.name for p in (payload / "store/runs").iterdir()], [self.a])
        self.assertTrue((payload / "cases/a/empty").is_dir())
        self.assertEqual((payload / "cases/a/unknown.json").read_bytes(),
                         (self.inventory / "a/unknown.json").read_bytes())
        self.assertEqual((payload / "store/shared/source_register.json").read_bytes(),
                         self.shared.read_bytes())
        plan = self.cli("plan")
        self.assertEqual(plan, self.cli("plan"))
        self.assertEqual(plan["purge"], "BLOCKED")
        self.assertEqual(plan["delete"], [])
        self.assertEqual(plan["files"]["cases/a/unknown.json"]["action"], "KEEP")
        self.assertIn(f"store/runs/{self.a}/r2/a1/receipt.json", plan["files"])

    def test_requires_restoration_proof_and_rejects_later_changes(self):
        self.cli("pack")
        self.cli("plan", ok=False)
        self.cli("restore")
        self.cli("plan")
        put(self.inventory / "a/after.json", {"new": True})
        self.cli("plan", ok=False)

    def test_checksum_identity_and_archive_tampering(self):
        self.cli("pack")
        self.cli("restore", uid=self.b, ok=False)
        self.cli("restore", pin="0" * 64, ok=False)
        extra = self.archive / "data/extra"
        extra.write_text("unregistered")
        self.cli("restore", ok=False)
        extra.rename(self.root / "preserved")
        put(self.archive / "data/cases/a/unknown.json", {"changed": True})
        self.cli("restore", ok=False)
        self.assertFalse(self.restored.exists())

    def test_occupied_nested_traversal_and_interrupted_copy(self):
        self.cli("pack")
        self.cli("pack", ok=False)
        self.cli("restore", target=self.archive / "below", ok=False)
        self.cli("restore", target=self.root / "absent/../sibling", ok=False)
        self.restored.mkdir()
        self.cli("restore", ok=False)
        self.cli("plan", ok=False)
        (self.archive / "manifest.json").rename(self.root / "unpublished")
        self.cli("restore", target=self.root / "new", ok=False)

    def test_symlink_copy_and_ambiguous_identity(self):
        linked = self.inventory / "a/link"
        linked.symlink_to(self.inventory / "b", target_is_directory=True)
        self.cli("pack", ok=False)
        linked.rename(self.root / "link")
        shutil.copytree(self.inventory / "a", self.inventory / "duplicate")
        self.cli("pack", ok=False)
        self.assertFalse(self.archive.exists())

    def test_restore_and_dependency_are_rechecked(self):
        self.cli("pack")
        self.cli("restore")
        put(self.restored / "data/cases/a/unknown.json", {"corrupt": True})
        self.cli("plan", ok=False)
        self.restored = self.root / "second"
        self.cli("restore")
        self.shared.write_text("[]")
        self.cli("plan", ok=False)

    def test_interruption_during_copy_never_publishes_manifest(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import voyage_archive
        before = snapshot(self.inventory)
        with patch.object(shutil, "copyfileobj", side_effect=InterruptedError("stop")):
            with self.assertRaises(InterruptedError):
                voyage_archive.execute("pack", self.inventory, self.store, self.a, self.archive)
        self.assertEqual(snapshot(self.inventory), before)
        self.assertTrue(self.archive.is_dir())
        self.assertFalse((self.archive / "manifest.json").exists())
        self.cli("pack", ok=False)

    def test_change_during_copy_invalidates_the_result(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import voyage_archive
        copy = shutil.copyfileobj

        def concurrent_writer(src, dst):
            copy(src, dst)
            put(self.inventory / "a/new.json", {"new": True})

        with patch.object(shutil, "copyfileobj", side_effect=concurrent_writer):
            with self.assertRaises(ValueError):
                voyage_archive.execute("pack", self.inventory, self.store, self.a, self.archive)
        self.assertFalse((self.archive / "manifest.json").exists())

    def test_misfiled_receipt_cannot_import_the_neighbour(self):
        put(self.store / "runs" / self.a / "r1/a1/receipt.json", {"case_id": self.b})
        self.cli("pack", ok=False)
        self.assertFalse(self.archive.exists())

    def test_unavailable_original_does_not_prevent_isolated_restoration(self):
        self.cli("pack")
        self.inventory.rename(self.root / "offline-cases")
        self.store.rename(self.root / "offline-store")
        self.cli("restore")
        self.cli("plan", ok=False)

    def test_nested_case_and_foreign_shared_claims_are_blocked(self):
        put(self.shared, [{"id": "common", "claims_supported": ["claim-of-b"]}])
        self.cli("pack", ok=False)
        self.assertFalse(self.archive.exists())
        put(self.shared, [])
        shutil.copytree(self.inventory / "b", self.inventory / "a/nested")
        self.cli("pack", ok=False)
        self.assertFalse(self.archive.exists())

    def test_archive_manifest_change_during_restore_prevents_receipt(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
            import voyage_archive
        self.cli("pack")
        copy = voyage_archive.copy_new

        def tamper(entries, destination):
            copy(entries, destination)
            put(self.archive / "manifest.json", {})

        with patch.object(voyage_archive, "copy_new", side_effect=tamper):
            with self.assertRaises(ValueError):
                voyage_archive.execute("restore", self.inventory, self.store, self.a,
                                       self.archive, self.restored, self.pin)
        self.assertFalse((self.restored / "restoration.json").exists())
