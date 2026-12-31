"""Mutation tests for the shared opt-in historical reader."""
import json
from pathlib import Path
import sys
import shutil
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "examples/portugal_norte"
sys.path.insert(0, str(ROOT / "scripts"))
from reader_recovery import sha, validate_use
from build_story_scaffold import build_scaffold
from build_drafting_packets import build_packets


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class PassageTests(unittest.TestCase):
    def test_exact_quote_wrong_usage(self):
        spec = read(P / "00_method/reprise.json")
        material = read(P / "05_sources" / spec["corpus"]["evidence"])
        fragments = {item["id"]: item for item in material["fragments"]}

        def review(fid, **changes):
            f = fragments[fid]
            use = dict(claim_id=f["claim_id"], context=f.get("context", f["locator"]),
                       objection=f.get("interpretive_limit", "Ne démontre pas la localisation du relais."))
            validate_use(f, spec["exceptions"], **{**use, **changes})

        for fid in ["PT-F136", "PT-F149"]:
            with self.assertRaisesRegex(ValueError, "reserved"):
                review(fid)
        review("PT-F225")
        for mutation in [dict(claim_id="PT-C286"), dict(context=" "), dict(objection=None),
                         dict(context=fragments["PT-F225"]["excerpt"])]:
            with self.assertRaises(ValueError):
                review("PT-F225", **mutation)


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / P.name
        shutil.copytree(P, self.project, ignore=shutil.ignore_patterns("porto_reconstruction"))
        self.questions = self.project / "08_questions"
        self.spec = self.project / "00_method/reprise.json"

    def test_nested_orphan_and_suffixed_register(self):
        path = self.questions / "question_register.json"
        records = read(path)
        write(path, records[:-1])
        suffix = self.questions / "question_register_extra.json"
        write(suffix, records[-1:])
        self.assertEqual(len(build_scaffold(self.project)["recovery"]["routes"]), 14)
        note = self.questions / "visite/dialogue.json"
        note.parent.mkdir()
        write(note, {"id": "terrain", "note": "inscription au musée"})
        with self.assertRaisesRegex(ValueError, "unrouted"):
            build_scaffold(self.project)

        spec = read(self.spec)
        spec["field_notes"]["visite/dialogue.json"] = {"reserve": "À localiser", "sha256": sha(note)}
        write(self.spec, spec)
        self.assertEqual(len(build_scaffold(self.project)["recovery"]["routes"]), 14)

        (self.questions / "question_register_bad.json").write_text("[", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            build_scaffold(self.project)

    def test_unrouted_view(self):
        path = self.project / "09_output/illustrations/PT-R24.json"
        views = read(path)
        views[0]["placement"]["arc_ref"] = "ARC-absent"
        write(path, views)
        with self.assertRaisesRegex(ValueError, "illustration"):
            build_scaffold(self.project)

    def test_duplicates_and_packet_loss(self):
        spec = read(self.spec)
        target = next(iter(spec["retrieval"].values()))
        target.append(target[0])
        write(self.spec, spec)
        with self.assertRaisesRegex(ValueError, "retrieval"):
            build_packets(self.project, self.root / "duplicated", "from_scratch")
        target.pop()
        write(self.spec, spec)
        from unittest.mock import patch
        from build_drafting_packets import build_packet

        def without_one(*args, **kwargs):
            packet = build_packet(*args, **kwargs)
            packet["evidence"]["fragments"].pop()
            return packet

        for mode in ("iterative", "from_scratch"):
            with patch("build_drafting_packets.build_packet", side_effect=without_one):
                with self.assertRaisesRegex(ValueError, "lost routed fragment"):
                    build_packets(self.project, self.root / mode, mode)

    def test_move_or_corrupt_claim(self):
        path = next(self.project.glob("01_arcs/ARC-01/claims/*.json"))
        other = self.project / "01_arcs/ARC-02/claims" / path.name
        path.rename(other)
        with self.assertRaisesRegex(ValueError, "misplaced claim"):
            build_scaffold(self.project)
        other.write_text("{", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            build_scaffold(self.project)

    def test_hil_ambiguity_even_when_filenames_differ(self):
        from graph_loopback import hil_note
        path = self.project / "02_hil/HIL-01_extra/questions.md"
        path.parent.mkdir()
        path.write_text("Question supplémentaire", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            hil_note(self.project, "HIL-01", allow_lecture=True)
