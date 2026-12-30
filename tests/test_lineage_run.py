import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

from tests.test_voyage_identity import snapshot

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class LineageRunTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.engine = self.root / "engine"
        scripts = self.engine / "scripts"
        scripts.mkdir(parents=True)
        for name in ("voyage_identity.py", "audit_reader_lineage.py", "lineage_run.py",
                     "voyage_archive.py"):
            shutil.copyfile(SCRIPTS / name, scripts / name)
        self.git("init", "-q")
        self.git("add", "scripts")
        self.git("commit", "-qm", "fixture")
        self.cases = self.root / "cases"
        self.store = self.root / "store"
        self.shared = self.store / "shared/source_register.json"
        write_json(self.shared, [{"id": "SHARED", "url": "https://example.org/shared"}])
        self.a, self.b = self.case("a"), self.case("b")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            cwd=self.engine, text=True).strip()

    def case(self, name):
        case_id = str(uuid4())
        case = self.cases / name
        write_json(case / "project.json", {
            "name": "Lille", "version": 3, "method": "tourisme-etude-historico-geographique",
            "case_id": case_id, "destination": "Lille", "stay": ["2026-01-01", "2026-01-02"]})
        write_json(case / "00_method/output_state.json",
                   {"schema_version": 1, "canonical_markdown": "09_output/report.md"})
        write_json(case / "05_sources/source_register.json",
                   [{"id": name, "url": f"https://example.org/{name}", "claims_supported": [name]}])
        (case / "09_output").mkdir()
        (case / "09_output/report.md").write_text(
            f"# Lille\n[local](https://example.org/{name}) [commun](https://example.org/shared)\n")
        return case_id

    def invoke(self, case, run="run1", attempt="try1", mode="record", *, refused=False):
        before = snapshot(self.cases), snapshot(self.store)
        result = subprocess.run(
            [sys.executable, self.engine / "scripts/lineage_run.py", mode, "--inventory", self.cases,
             "--store", self.store, "--case-id", case, "--run-id", run, "--attempt-id", attempt],
            text=True, capture_output=True)
        self.assertEqual(before[0], snapshot(self.cases))
        if refused or mode == "verify":
            self.assertEqual(before[1], snapshot(self.store))
        self.assertEqual(result.returncode, 2 if refused else 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return self.store / "runs" / case / run / attempt

    def test_two_runs_two_attempts_and_a_neighbour(self):
        first = self.invoke(self.a)
        saved = snapshot(first)
        retry = self.invoke(self.a, attempt="try2")
        other = self.invoke(self.a, run="run2")
        neighbour = self.invoke(self.b)
        self.assertEqual(snapshot(first), saved)
        self.invoke(self.a, mode="verify")
        self.invoke(self.a, refused=True)
        export = "exports/lineage.json"
        payload = (first / export).read_bytes()
        self.assertEqual(payload, (retry / export).read_bytes())
        self.assertEqual(payload, (other / export).read_bytes())
        self.assertNotEqual(payload, (neighbour / export).read_bytes())
        entries = json.loads(payload)["sections"][0]["registered_sources"]
        self.assertEqual([row["id"] for row in entries], ["a", "SHARED"])
        receipt = json.loads((first / "receipt.json").read_bytes())
        self.assertEqual(receipt["engine"]["sha"], self.git("rev-parse", "HEAD"))
        self.assertEqual(receipt["output_sha256"], hashlib.sha256(payload).hexdigest())
        self.assertEqual(receipt["case_id"], self.a)
        self.assertEqual(receipt["attempt_id"], "try1")
        self.assertEqual(receipt["run_id"], "run1")
        self.assertIn("shared/source_register.json", receipt["inputs"])
        self.assertIn("00_method/output_state.json", receipt["inputs"])

    def test_move_by_copy_and_return_to_original_inventory(self):
        self.invoke(self.a)
        original = self.cases
        saved = snapshot(original)
        self.cases = self.root / "copy"
        shutil.copytree(original, self.cases)
        (self.cases / "a").rename(self.cases / "relocated")
        self.invoke(self.a, mode="verify")
        self.cases = original
        self.invoke(self.a, mode="verify")
        self.assertEqual(snapshot(original), saved)

    def test_isolated_archive_replays_with_pinned_engine(self):
        self.invoke(self.a)
        self.invoke(self.a, run="run2")
        neighbour = self.invoke(self.b)
        before = snapshot(self.cases), snapshot(self.store)
        restored = self.root / "restored"

        def archive(mode, *extra):
            output = subprocess.check_output([
                sys.executable, self.engine / "scripts/voyage_archive.py", mode,
                "--case-id", self.a, "--inventory", self.cases, "--store", self.store,
                "--archive", self.root / "archive", *extra])
            return json.loads(output)

        pin = archive("pack")["sha256"]
        arguments = ("--restored", restored, "--sha256", pin)
        archive("restore", *arguments)
        self.assertEqual(archive("plan", *arguments)["purge"], "BLOCKED")
        self.assertEqual((snapshot(self.cases), snapshot(self.store)), before)
        self.assertTrue(neighbour.is_dir())
        self.cases, self.store = restored / "data/cases", restored / "data/store"
        self.assertFalse((self.store / "runs" / self.b).exists())
        self.invoke(self.a, mode="verify")
        self.invoke(self.a, run="run2", mode="verify")

    def test_modified_input_output_or_receipt_is_not_resumable(self):
        dest = self.invoke(self.a)
        for path in (self.shared, self.cases / "a/09_output/report.md",
                     self.cases / "a/00_method/output_state.json",
                     dest / "exports/lineage.json", dest / "receipt.json"):
            with self.subTest(path=path):
                data = path.read_bytes()
                path.write_bytes(data + b" ")
                self.invoke(self.a, mode="verify", refused=True)
                path.write_bytes(data)
        self.shared.write_bytes(b"[]")
        self.invoke(self.a, attempt="other", refused=True)

    def test_engine_pin_and_modified_checkout(self):
        self.invoke(self.a)
        self.git("commit", "--allow-empty", "-qm", "new engine")
        self.invoke(self.a, mode="verify", refused=True)
        self.invoke(self.a, attempt="try2", refused=True)
        self.invoke(self.a, run="run2")
        script = self.engine / "scripts/audit_reader_lineage.py"
        script.write_text(script.read_text() + "\n# local edit\n")
        self.invoke(self.a, run="run2", mode="verify", refused=True)
        self.invoke(self.a, run="run3", refused=True)

    def test_missing_linked_colliding_and_out_of_scope_inputs(self):
        self.invoke(self.a, run="../escape", refused=True)
        self.invoke(self.a, attempt="/outside", refused=True)
        self.invoke(self.a, mode="verify", refused=True)
        self.invoke(str(uuid4()), refused=True)
        self.shared.rename(self.root / "backup")
        self.invoke(self.a, refused=True)
        self.shared.symlink_to(self.root / "backup")
        self.invoke(self.a, refused=True)
        self.shared.unlink()
        write_json(self.shared, [{"id": "a", "url": "https://example.org/shared"}])
        self.invoke(self.a, refused=True)
        write_json(self.shared, [])
        state = self.cases / "a/00_method/output_state.json"
        write_json(state, {"schema_version": 1, "canonical_markdown": "../b/09_output/report.md"})
        self.invoke(self.a, refused=True)

    def test_interrupted_attempt_and_linked_output_are_preserved(self):
        first = self.invoke(self.a)
        (first / "receipt.json").rename(first / "partial")
        self.invoke(self.a, mode="verify", refused=True)
        self.invoke(self.a, refused=True)
        (first.parent / "try2").symlink_to(self.cases / "b", target_is_directory=True)
        self.invoke(self.a, attempt="try2", refused=True)

    def test_shared_metadata_cannot_supply_a_neighbours_claims(self):
        write_json(self.shared, [{"id": "SHARED", "url": "https://example.org/shared",
                                  "claims_supported": ["claim-of-a"]}])
        self.invoke(self.b, refused=True)

    def test_duplicate_keys_cannot_select_an_input(self):
        self.shared.write_text('[{"id": "s1", "id": "s2", "url": "https://example.org/shared"}]')
        self.invoke(self.a, refused=True)
        write_json(self.shared, [])
        state = self.cases / "a/00_method/output_state.json"
        state.write_text('{"schema_version":1,"canonical_markdown":"other.md",'
                         '"canonical_markdown":"09_output/report.md"}')
        self.invoke(self.a, refused=True)

    def test_unrelated_temp_files_do_not_change_the_audit(self):
        self.invoke(self.a)
        write_json(self.cases / "a/09_output/tmp/test.json", {"test": True})
        self.invoke(self.a, mode="verify")
        self.invoke(self.a, attempt="try2")

    def test_existing_pin_cannot_be_replaced_silently(self):
        first = self.invoke(self.a)
        pin = first.parent / "inputs.json"
        data = json.loads(pin.read_bytes())
        data["engine"]["sha"] = "0" * 40
        write_json(pin, data)
        self.invoke(self.a, mode="verify", refused=True)
        self.invoke(self.a, attempt="try2", refused=True)
