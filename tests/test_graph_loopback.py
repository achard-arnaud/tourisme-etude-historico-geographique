import hashlib
import json
from pathlib import Path
import subprocess
import sys

from tests.test_source_coverage import ROOT, SourceFixture, fingerprint, put
from tests.test_voyage_identity import snapshot

SCRIPT = ROOT / "scripts/graph_loopback.py"
LILLE_PLAN = ROOT / "tests/fixtures/lille_loopback.json"
LILLE_SNAPSHOT = ROOT / "tests/fixtures/lille_snapshot"


class LoopbackTests(SourceFixture):
    def setUp(self):
        super().setUp()
        self.graph = self.project / "04_graph"
        self.graph.mkdir()
        (self.graph / "nodes.jsonl").write_text('{"id":"A"}\n{"id":"B"}\n{"id":"X"}\n')
        self.edge = {"from": "A", "relation": "CONNECTED", "to": "B",
                     "source_ids": ["S"], "claim_ids": ["C"]}
        self.write_edge()
        self.hil = self.project / "02_hil/HIL-01/questions.md"
        self.hil.parent.mkdir(parents=True)
        self.hil.write_text("Question sur les institutions")
        self.probe = {"claim_id": "C", "hil": "HIL-01", "question": "Quel usage ?",
                      "mechanism": "taxation", "alternative": "transit",
                      "falsifier": "tarif absent du registre exhaustif", "stop": "deux registres",
                      "max_sources": 2}
        self.plan = {"schema_version": 1, "case_id": self.uid, "focus": {"nodes": ["A", "X"], "claims": ["C"]},
                     "inventory_sha256": self.inventory_pin(self.project), "questions": [self.probe]}

    def write_edge(self):
        put(self.graph / "edges.jsonl", self.edge)

    def invoke(self, *, evidence=False, previous=None, expect=0, lille=False, run="run1"):
        project = LILLE_SNAPSHOT if lille else self.project
        plan = self.root / "plan.json"
        put(plan, self.plan)
        args = [sys.executable, SCRIPT, "--project", project, "--plan", LILLE_PLAN if lille else plan,
                "--run-id", run, "--agent", "unit-test"]
        if evidence:
            self.packet["inventory_sha256"] = self.inventory_pin(self.project)
            for ed, reading in zip(self.catalog, self.packet["readings"]):
                reading["edition_sha256"] = fingerprint(ed)
            put(self.root / "packet.json", self.packet)
            put(self.root / "catalog.json", self.catalog)
            args += ["--evidence", self.root / "packet.json", "--catalog", self.root / "catalog.json"]
        if previous is not None:
            path = self.root / "last.json"
            put(path, previous)
            args += ["--previous", path, "--previous-sha256", hashlib.sha256(path.read_bytes()).hexdigest()]
        before = snapshot(self.root)
        proc = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(proc.returncode, expect, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("texte témoin", proc.stdout)
        self.assertTrue(proc.stdout, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["automatic_promotion"], False)
        self.assertEqual(data["candidate_approval"], False)
        self.assertEqual(data["automatic_mutations"], False)
        if expect:
            self.assertEqual(data["status"], "blocked")
        return data

    def test_isolation_and_no_proof_are_useful_results(self):
        receipt = self.invoke()
        self.assertEqual(receipt, self.invoke())
        self.assertEqual(receipt["status"], "no_new_evidence")
        self.assertEqual(receipt["structural"]["isolated_nodes"], ["X"])
        self.assertEqual(receipt["evidence"]["unread_sources"], ["S"])
        self.assertEqual(len(receipt["evidence"]["edges_without_fragments"]), 1)
        self.assertEqual(receipt["questions"][0]["test_status"], "not_run")
        self.assertEqual(receipt["questions"][0]["status"], "candidate_not_applied")
        self.assertTrue(receipt["inputs"]["04_graph/edges.jsonl"])
        self.assertTrue(receipt["inputs"]["02_hil/HIL-01/questions.md"])

    def test_second_pass_stages_typed_provenance_without_approval(self):
        first = self.invoke()
        receipt = self.invoke(evidence=True, previous=first)
        self.assertEqual(receipt["attempt"], 2)
        self.assertEqual(receipt["before"], first["after"])
        self.assertEqual(receipt["status"], "candidate_evidence")
        item, = receipt["proposals"]
        self.assertEqual(item["claim_id"], "C")
        self.assertEqual(item["type"], "source_fact")
        self.assertEqual(item["fragment_id"], "F1")
        self.assertEqual(item["locator"], "p. 5")
        self.assertEqual(item["reading_agent"], "fixture")
        self.assertEqual(item["auditor"], "unit-test")
        self.assertEqual(item["edge"], ["A", "CONNECTED", "B"])
        self.assertEqual(item["status"], "candidate_not_applied")
        self.assertEqual(receipt["after"]["claims"]["C"], "candidate")
        self.assertEqual(receipt["stop"], "attempt_limit")
        self.invoke(previous=receipt, expect=2)

    def test_counterexample_overrides_usable_fragment(self):
        self.catalog.append(dict(self.edition, version="v2"))
        self.packet["readings"].append(dict(self.reading, version="v2"))
        self.packet["fragments"].append(dict(self.fragment, id="F2", version="v2", stance="contradicts"))
        result = self.invoke(evidence=True)
        self.assertEqual(result["evidence"]["contested_claims"], ["C"])
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["after"]["claims"]["C"], "contested")
        self.assertIn("F2", result["evidence"]["fragments"])

    def test_unread_fragment_wrong_source_and_unresolved_endpoint(self):
        self.fragment["read"] = False
        self.assertEqual(self.invoke(evidence=True)["proposals"], [])
        self.fragment["read"] = True
        self.edge["source_ids"] = ["absent"]
        self.edge["to"] = "missing"
        self.write_edge()
        result = self.invoke(evidence=True)
        self.assertEqual(result["structural"]["missing_sources"], ["absent"])
        self.assertEqual(result["structural"]["unresolved_endpoints"], ["missing"])
        self.assertEqual(result["proposals"], [])

    def test_unknown_focus_and_no_trigger_do_not_silently_scan(self):
        self.plan["focus"]["nodes"] = ["unknown"]
        result = self.invoke(expect=2)
        self.assertIn("unknown", result["reason"])
        self.plan["focus"] = {"nodes": [], "claims": []}
        (self.graph / "nodes.jsonl").write_text("{")
        self.assertEqual(self.invoke()["status"], "no_change")

    def test_resume_rejects_changed_run_snapshot_or_plan(self):
        first = self.invoke()
        self.invoke(previous=first, run="other", expect=2)
        self.probe["stop"] = "other"
        self.invoke(previous=first, expect=2)
        self.probe["stop"] = "deux registres"
        self.hil.write_text("changed")
        self.invoke(previous=first, expect=2)

    def test_same_blockage_stops_and_lost_candidate_is_reported(self):
        blocked = self.invoke()
        self.assertEqual(self.invoke(previous=blocked)["stop"], "repeated_blockage")
        first = self.invoke(evidence=True)
        self.assertEqual(self.invoke(previous=first)["status"], "evidence_regressed")

    def test_refuting_test_and_bound_are_required(self):
        self.probe["max_sources"] = 0
        self.invoke(expect=2)
        self.probe["max_sources"] = 2
        self.probe.pop("falsifier")
        self.invoke(expect=2)

    def test_lille_snapshot_keeps_structural_and_historical_gaps_distinct(self):
        result = self.invoke(lille=True)
        self.assertEqual(result["structural"]["unresolved_endpoints"], [])
        self.assertEqual(result["structural"]["isolated_nodes"],
                         ["BOULOGNE", "CALAIS", "EUROMETROPOLE", "ROUBAIX", "VALMY1792"])
        self.assertEqual(result["structural"]["isolated_claims"], ["C-LIL-005", "C-LIL-008", "C-LIL-010"])
        self.assertEqual(len(result["structural"]["edges_without_claims"]), 6)
        self.assertEqual(len(result["evidence"]["edges_without_fragments"]), 23)
        self.assertEqual(result["status"], "no_new_evidence")
        self.assertEqual(result["proposals"], [])

    def test_removed_objection_does_not_create_new_support(self):
        self.packet["fragments"].append(dict(self.fragment, id="objection", stance="contradicts"))
        prior = self.invoke(evidence=True)
        self.packet["fragments"].pop()
        receipt = self.invoke(evidence=True, previous=prior)
        self.assertEqual(receipt["status"], "evidence_regressed")
        self.assertEqual(receipt["proposals"], [])
        self.assertEqual(receipt["withdrawn_objections"], ["C"])

    def test_relabelling_or_copying_a_fragment_is_not_a_new_finding(self):
        first = self.invoke(evidence=True)
        self.fragment["id"] = "renamed"
        self.reading["agent"] = "other-reader"
        self.packet["fragments"].append(dict(self.fragment, id="duplicate"))
        receipt = self.invoke(evidence=True, previous=first)
        self.assertEqual(receipt["status"], "no_new_evidence")
        self.assertEqual(receipt["before"]["candidate_links"], receipt["after"]["candidate_links"])

    def test_switching_to_a_different_scope_is_never_an_identical_replay(self):
        first = self.invoke(evidence=True)
        self.fragment["period"] = [1220, 1260]
        self.assertEqual(self.invoke(evidence=True, previous=first)["status"], "evidence_regressed")

    def test_partial_or_mismatched_join_remains_visible(self):
        put(self.register, [self.source, dict(self.source, id="S2")])
        self.plan["inventory_sha256"] = self.inventory_pin(self.project)
        self.edge["source_ids"] = ["S2"]
        self.write_edge()
        self.assertEqual(self.invoke(evidence=True)["proposals"], [])
        self.edge["source_ids"] = ["S", "S2"]
        self.write_edge()
        result = self.invoke(evidence=True)
        self.assertEqual(result["evidence"]["unmatched_edge_sources"][0]["source_ids"], ["S2"])
        self.assertEqual(len(result["proposals"]), 1)

    def test_empty_focus_cannot_resume_a_prior_review(self):
        first = self.invoke()
        self.plan["focus"] = {"nodes": [], "claims": []}
        self.invoke(previous=first, expect=2)
