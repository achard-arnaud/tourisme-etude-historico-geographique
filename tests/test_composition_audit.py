import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.test_voyage_identity import snapshot

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/qa_composition_pipeline.py"
LILLE_SNAPSHOT = ROOT / "tests/fixtures/lille_snapshot"


class CompositionAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "lille"
        shutil.copytree(LILLE_SNAPSHOT, self.project)
        self.output = self.project / "09_output"

    def run_check(self, *args):
        return subprocess.run([sys.executable, SCRIPT, self.project, *args],
                              capture_output=True, text=True)

    def test_check_only_preserves_outputs_even_when_stale_or_missing(self):
        (self.output / "story_scaffold.json").write_text("stale")
        (self.output / "reader_plan.json").rename(self.output / "saved.json")
        before = snapshot(self.project)
        result = self.run_check("--check-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(snapshot(self.project), before)
        self.assertIn("orphan_claims=3", result.stdout)

    def test_check_only_keeps_the_endpoint_gate_on_failure(self):
        with (self.project / "04_graph/edges.jsonl").open("a") as stream:
            stream.write('\n{"from":"LILLE","relation":"TEST","to":"absent"}\n')
        before = snapshot(self.project)
        result = self.run_check("--check-only")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unresolved graph fragment", result.stderr)
        self.assertEqual(snapshot(self.project), before)

    def test_unknown_option_cannot_trigger_generation(self):
        before = snapshot(self.project)
        self.assertEqual(self.run_check("--check-onyl").returncode, 2)
        self.assertEqual(snapshot(self.project), before)

    def test_legacy_generation_counts_explicit_tags_as_links(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        scaffold = json.loads((self.output / "story_scaffold.json").read_bytes())
        self.assertEqual(scaffold["diagnostics"]["graph_orphan_claim_ids"],
                         ["C-LIL-005", "C-LIL-008", "C-LIL-010"])
        self.assertIn("3 graph-orphan claims", (self.output / "story_scaffold.mmd").read_text())
        self.assertIn("profile_id", json.loads((self.output / "reader_plan.json").read_bytes()))

    def test_single_tagged_edge_file_cannot_hide_other_edge_lists(self):
        extra = self.project / "04_graph/edges_more.jsonl"
        extra.write_text(json.dumps({"id": "test-edge", "from": "LILLE", "to": "ROUBAIX",
                                     "relation": "TEST", "claim_ids": ["C-LIL-010"]}))
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        scaffold = json.loads((self.output / "story_scaffold.json").read_bytes())
        self.assertEqual(scaffold["coverage"]["graph_edges"], 24)
        self.assertEqual(scaffold["diagnostics"]["graph_orphan_claim_ids"], ["C-LIL-005", "C-LIL-008"])
