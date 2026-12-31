"""Mutation tests for the pinned candidate and paragraph review."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "examples/portugal_norte"
OUT = P / "09_output/porto_traversees"
sys.path.insert(0, str(ROOT / "scripts"))
from edition_review import check_review, check_edition
from tests.test_porto_recovery import load


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class PassageTests(unittest.TestCase):
    def setUp(self):
        q = "PT-Q03"
        routes = read(P / "09_output/story_scaffold.json")["recovery"]["routes"]
        self.route = next(r for r in routes if r["id"] == q)
        self.placement = read(OUT / "montage.json")["placements"][q]
        self.review = read(P / "00_method/review_r25.json")[q]
        self.selected = read(P / "00_method/reprise.json")["retrieval"][q]
        self.chapters = {s["id"]: s for f in (OUT / "parties").glob("*.json")
                         for s in read(f)["chapters"]}
        self.paragraphs = {f"{sid}-{i:02}": p for sid, s in self.chapters.items()
                           for i, p in enumerate(s["paragraphs"], 1)}

    def validate(self):
        check_review(self.route, self.placement, self.review, self.paragraphs, self.selected)

    def test_return_lost_keeping_all_fragments_and_word_counts(self):
        self.validate()
        target = self.paragraphs["E4-07"]
        target["text"] = target["text"].replace("devoir du vin", "devoir du pain")
        with self.assertRaisesRegex(ValueError, "stale passage review"):
            self.validate()

    def test_empty_return_chapter(self):
        self.chapters["E4"]["paragraphs"] = []
        with self.assertRaisesRegex(ValueError, "broken return"):
            load("check_r24").validate_home(self.route, self.placement, self.chapters, self.selected)

    def test_incorrect_evidence_or_mechanism(self):
        self.review["return"]["fragment"] = "PT-F233"
        with self.assertRaisesRegex(ValueError, "missing return evidence"):
            self.validate()
        self.review["return"]["fragment"] = "PT-F243"
        self.route["mechanism"] = "another explanation"
        with self.assertRaisesRegex(ValueError, "stale passage review"):
            self.validate()


class EditionTests(unittest.TestCase):
    def setUp(self):
        self.pin = read(P / "00_method/edition_r25.json")
        self.manifest = read(OUT / "edition.json")
        self.files = {name: (OUT / name).read_text(encoding="utf-8")
                      for name in [*self.manifest["outputs"], "edition.json"]}
        self.canonical = P / read(P / "00_method/output_state.json")["canonical_markdown"]

    def test_substitute_other_valid_edition_and_its_digest(self):
        import hashlib
        check_edition(P, OUT, self.pin, self.files, self.canonical)
        self.files["recit.md"] = (OUT.parent / "porto_chronologique/recit.md").read_text(encoding="utf-8")
        self.manifest["outputs"]["recit.md"] = hashlib.sha256(self.files["recit.md"].encode()).hexdigest()
        self.files["edition.json"] = json.dumps(self.manifest)
        with self.assertRaisesRegex(ValueError, "unreviewed manuscript"):
            check_edition(P, OUT, self.pin, self.files, self.canonical)

    def test_no_write_to_canonical_or_other_directory(self):
        with self.assertRaisesRegex(ValueError, "unsafe edition output"):
            check_edition(P, OUT, self.pin, self.files, OUT / "recit.md")
        with self.assertRaisesRegex(ValueError, "unreviewed edition directory"):
            check_edition(P, OUT.parent, self.pin, self.files, self.canonical)

    def test_changed_route_or_annex_requires_new_review(self):
        for name in ("edition.json", "notes.md"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "changed edition file"):
                check_edition(P, OUT, self.pin, {**self.files, name: self.files[name] + " "}, self.canonical)
