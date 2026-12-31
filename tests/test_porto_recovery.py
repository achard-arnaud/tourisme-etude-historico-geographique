"""Exercise the actual candidate, including the two packet modes, on every CI run."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "examples/portugal_norte"
sys.path.insert(0, str(ROOT / "scripts"))
from reader_recovery import scaffold_gaps
from graph_loopback import hil_note
from build_story_scaffold import build_scaffold


def load(name):
    spec = importlib.util.spec_from_file_location(name, P / ("00_method/" + name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PortoRecovery(unittest.TestCase):
    def test_candidate_rebuild(self):
        metrics = load("check_r24").run()
        self.assertEqual((metrics["questions"], metrics["pillars"]), (14, 8))
        self.assertEqual(metrics["available"], metrics["cited"] + metrics["held_out"])
        self.assertEqual(metrics["detours"], 5)

    def test_lost_or_changed_field_note(self):
        questions = json.loads((P / "08_questions/question_register.json").read_text())
        with self.assertRaisesRegex(ValueError, "question route"):
            scaffold_gaps(P, questions[1:])
        with patch("reader_recovery.sha", return_value="not-the-pinned-note"):
            with self.assertRaisesRegex(ValueError, "field note changed"):
                scaffold_gaps(P, questions)

    def test_no_empty_echo_or_unrelated_passage(self):
        validate = load("check_r24").validate_home
        row = dict(id="Q", act="I", echo="J")
        section = dict(paragraphs=[dict(refs=["F"])])
        for echo, ids in [("I1", ["F"]), ("J1", ["G"])]:
            with self.assertRaises(ValueError):
                validate(row, {"home": "I1", "return": echo, "reading": "x"},
                         {"I1": section, "J1": section}, ids)

    def test_missing_arc_is_visible(self):
        real_glob = Path.glob

        def without_header(path, pattern):
            return (f for f in real_glob(path, pattern)
                    if f != P / "01_arcs/ARC-01/ARC.md")
        with patch.object(Path, "glob", without_header):
            with self.assertRaisesRegex(ValueError, "omitted claim arcs"):
                build_scaffold(P)

    def test_pillar_resolution(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "02_hil"
            a = folder / "HIL-01_first/lecture.md"
            b = folder / "HIL-01_second/lecture.md"
            a.parent.mkdir(parents=True)
            a.touch()
            self.assertEqual(hil_note(Path(work), "HIL-01", allow_lecture=True), a)
            b.parent.mkdir()
            b.touch()
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                hil_note(Path(work), "HIL-01", allow_lecture=True)
