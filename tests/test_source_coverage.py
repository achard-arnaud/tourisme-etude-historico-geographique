import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

from tests.test_voyage_identity import snapshot

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/audit_source_coverage.py"


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def fingerprint(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    return hashlib.sha256(raw.encode()).hexdigest()


class SourceFixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "voyage"
        self.uid = str(uuid4())
        put(self.project / "project.json", {"case_id": self.uid, "version": 3,
            "method": "tourisme-etude-historico-geographique", "name": "Lille",
            "destination": "Lille", "stay": ["2026-03-01", "2026-03-02"]})
        self.register = self.project / "05_sources/source_register_extra.json"
        self.source = {"id": "S", "title": "Étude", "url": "https://example.org/a",
                       "tier": "T1", "anchor_role": "canonical anchor", "claims_supported": ["C"]}
        put(self.register, [self.source])
        self.claim_path = self.project / "01_arcs/A01/claims/C.json"
        self.claim = {"id": "C", "type": "source_fact", "source_ids": ["S"], "claim": "Proposition",
                      "hil": "HIL-01", "confidence": "B"}
        put(self.claim_path, self.claim)
        self.edition = {"source_id": "S", "version": "v1", "language": "fr", "date": "2021",
                        "access": "permitted", "reproduction": "restricted", "kind": "scholarship",
                        "limits": "un seul quartier", "scope": "Lille", "period": [1200, 1300]}
        self.catalog = [self.edition]
        self.reading = {"source_id": "S", "version": "v1", "status": "read", "agent": "fixture",
                        "read_at": "2026-12-14", "coverage": "pp. 4–5", "locators": ["p. 4", "p. 5"], "tier_reason": "méthode et notes"}
        self.fragment = {"id": "F1", "claim_id": "C", "source_id": "S", "version": "v1",
                         "locator": "p. 5", "scope": "Lille", "period": [1237, 1237], "read": True,
                         "stance": "supports", "excerpt": "texte témoin",
                         "sha256": hashlib.sha256("texte témoin".encode()).hexdigest()}
        self.packet = {"schema_version": 1, "case_id": self.uid, "readings": [self.reading],
                       "claims": [{"id": "C", "scope": "Lille", "period": [1237, 1237]}],
                       "fragments": [self.fragment]}

    def inventory_pin(self, project):
        return fingerprint({p.relative_to(project).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in project.rglob("*.json") if p.is_file()
                            and p.relative_to(project).parts[0] in ("01_arcs", "project.json", "05_sources", "00_method")})

    def run_audit(self, project=None, evidence=True, ok=True):
        args = [sys.executable, SCRIPT, "--project", project or self.project]
        if evidence:
            put(self.root / "catalog.json", self.catalog)
            packet = copy.deepcopy(self.packet)
            packet.setdefault("inventory_sha256", self.inventory_pin(project or self.project))
            for reading in packet["readings"]:
                for edition in self.catalog:
                    if edition["version"] == reading["version"] and edition["source_id"] == reading["source_id"]:
                        reading.setdefault("edition_sha256", fingerprint(edition))
            put(self.root / "packet.json", packet)
            args.extend(["--catalog", self.root / "catalog.json", "--evidence", self.root / "packet.json"])
        before = snapshot(self.root)
        proc = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(before, snapshot(self.root))
        self.assertEqual(proc.returncode, 0 if ok else 2, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        if ok:
            self.assertNotIn("texte témoin", proc.stdout)
            return json.loads(proc.stdout)
        self.assertIn("error:", proc.stderr)


class SourceCoverageTests(SourceFixture):
    def test_explicit_import_never_promotes_or_discloses_passage(self):
        report = self.run_audit()
        self.assertEqual(report, self.run_audit())
        self.assertEqual(report["fragments"]["F1"]["gaps"], [])
        self.assertEqual(report["claims"]["C"]["status"], "candidate")
        self.assertEqual(report["claims"]["C"]["source_ids"], ["S"])
        self.assertEqual(report["promotions"], [])
        self.assertFalse(report["fragments"]["F1"]["reproduction_allowed"])

    def test_missing_fields_or_wrong_context_cannot_support_a_claim(self):
        for row, key, value, reason in [
            (self.reading, "status", "recommended", "not_read"),
            (self.reading, "status", "secondary_result", "not_read"),
            (self.reading, "tier_reason", "", "missing_tier_reason"),
            (self.fragment, "locator", "", "missing_locator"),
            (self.fragment, "locator", "p. 500", "outside_reading"),
            (self.fragment, "period", [1500, 1600], "outside_period"),
            (self.edition, "period", [1250, 1300], "outside_period"),
            (self.edition, "scope", "Roubaix", "outside_scope"),
            (self.edition, "kind", "artwork", "representation_only"),
            (self.edition, "kind", "institutional", "review_tier"),
            (self.edition, "reproduction", "unknown", "unknown_rights"),
            (self.edition, "access", "unknown", "unknown_rights"),
            (self.fragment, "read", False, "fragment_not_read"),
            (self.fragment, "excerpt", "texte modifié", "digest_mismatch"),
        ]:
            with self.subTest(key=key, value=value):
                original = row[key]
                row[key] = value
                result = self.run_audit()
                self.assertIn(reason, result["fragments"]["F1"]["gaps"])
                self.assertEqual(result["claims"]["C"]["status"], "gap")
                row[key] = original

    def test_counterevidence_survives_two_editions_and_unread_passage(self):
        self.catalog.append(dict(self.edition, version="v2"))
        self.packet["readings"].append(dict(self.reading, version="v2"))
        self.packet["fragments"].append(dict(self.fragment, id="F2", version="v2",
                                             stance="contradicts", read=False))
        result = self.run_audit()
        self.assertEqual(result["claims"]["C"]["status"], "contested")
        self.assertEqual(result["claims"]["C"]["fragment_ids"], ["F1", "F2"])
        self.assertIn("fragment_not_read", result["fragments"]["F2"]["gaps"])

    def test_shared_edition_does_not_convey_a_reading_or_a_claim(self):
        other = self.root / "other"
        import shutil
        shutil.copytree(self.project, other)
        meta = json.loads((other / "project.json").read_bytes())
        meta["case_id"] = str(uuid4())
        put(other / "project.json", meta)
        self.run_audit(project=other, ok=False)
        self.packet.update(case_id=meta["case_id"], readings=[], fragments=[])
        self.assertEqual(self.run_audit(other)["claims"]["C"]["status"], "gap")
        self.packet["readings"].append(dict(self.reading, status="recommended"))
        self.assertEqual(self.run_audit(other)["sources"]["S"]["readings"][0]["status"], "recommended")
        self.edition["claims_supported"] = ["C"]
        self.run_audit(other, ok=False)

    def test_reject_ambiguous_binding_duplicate_and_links(self):
        self.fragment["version"] = "v9"
        self.run_audit(ok=False)
        self.fragment["version"] = "v1"
        self.catalog.append(copy.copy(self.edition))
        self.run_audit(ok=False)
        self.catalog.pop()
        self.packet["fragments"].append(copy.copy(self.fragment))
        self.run_audit(ok=False)
        self.packet["fragments"].pop()
        put(self.register, [self.source, self.source])
        self.run_audit(ok=False)
        self.register.rename(self.root / "outside")
        self.register.symlink_to(self.root / "outside")
        self.run_audit(ok=False)

    def test_tiers_preserved_and_leads_remain_leads(self):
        for tier in range(6):
            put(self.register, [dict(self.source, tier=f"T{tier}")])
            result = self.run_audit()
            self.assertEqual(result["sources"]["S"]["tier"], f"T{tier}")
            if tier >= 3:
                self.assertEqual(result["claims"]["C"]["status"], "gap")
        put(self.register, [dict(self.source, anchor_role="lead")])
        self.assertEqual(self.run_audit()["claims"]["C"]["status"], "gap")

    def test_legacy_inventory_counts_all_registers_and_overrides(self):
        self.packet["fragments"] = []
        self.assertEqual(self.run_audit()["claims"]["C"]["status"], "gap")
        put(self.project / "00_method/v3_contract_overrides.json",
            {"sources": {"S": {"anchor_role": "specialist institutional anchor"}}})
        report = self.run_audit(evidence=False)
        self.assertIn("review_tier", report["sources"]["S"]["gaps"])
        self.assertEqual(report["sources"]["S"]["tier"], "T1")
        self.assertIn("missing_reading", report["sources"]["S"]["gaps"])

    def test_lille_links_do_not_count_as_fragments(self):
        report = self.run_audit(ROOT / "examples/lille", evidence=False)
        row = report["claims"]["C-LIL-001"]
        self.assertIn("MUSEE-HOSPICE", row["source_ids"])
        self.assertEqual(row["fragment_ids"], [])
        self.assertEqual(row["status"], "gap")
        self.assertIsNone(report["case_id"])

    def test_existing_reading_cannot_follow_a_changed_claim_or_edition(self):
        self.packet["inventory_sha256"] = self.inventory_pin(self.project)
        put(self.claim_path, dict(self.claim, claim="Autre proposition"))
        self.run_audit(ok=False)
        put(self.claim_path, self.claim)
        self.reading["edition_sha256"] = fingerprint(self.edition)
        self.edition["language"] = "en"
        self.run_audit(ok=False)

    def test_no_silent_tier_upgrade_or_empty_claim(self):
        put(self.register, [dict(self.source, tier="T5", anchor_role="lead")])
        put(self.project / "00_method/v3_contract_overrides.json",
            {"sources": {"S": {"tier": "T1", "anchor_role": "canonical anchor"}}})
        self.assertIn("review_override", self.run_audit()["fragments"]["F1"]["gaps"])
        put(self.register, [self.source])
        put(self.claim_path, dict(self.claim, claim=" "))
        self.assertEqual(self.run_audit()["claims"]["C"]["status"], "gap")
