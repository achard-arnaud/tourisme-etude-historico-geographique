"""Protect the reviewed baseline and the order of the eight editorial checkpoints."""
import csv
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from revise_narrative import assemble, paragraphs, read, revise, verify_dossier, source_packet

BOOK = ROOT / "examples/portugal_norte/09_output/porto_passages"


class RevisionTests(unittest.TestCase):
    def test_revisions_are_cumulative(self):
        previous = assemble(BOOK, 1)
        for n in range(2, 9):
            patch = read(BOOK / f"passes/{n:02}.json")
            result = assemble(BOOK, n)
            self.assertEqual(revise(previous["recit.md"], patch, n), result["recit.md"])
            self.assertNotIn("### Détour", result["recit.md"])
            self.assertEqual(set(paragraphs(previous["recit.md"])), set(paragraphs(result["recit.md"])))
            previous = result

    def test_partial_dossier_or_chapter(self):
        patch = read(BOOK / "passes/02.json")
        patch["dossier"]["sources"].pop()
        with self.assertRaisesRegex(ValueError, "incomplete sources"):
            verify_dossier(BOOK, patch, 2)
        patch["ecarts"].pop()
        with self.assertRaisesRegex(ValueError, "chapter review"):
            revise(assemble(BOOK, 1)["recit.md"], patch, 2)

    def test_reordered_or_altered_pass(self):
        text = assemble(BOOK, 1)["recit.md"]
        patch = read(BOOK / "passes/02.json")
        with self.assertRaisesRegex(ValueError, "stale checkpoint"):
            revise(text, patch, 3)
        patch["textes"]["G01"] += " Intervention."
        with self.assertRaisesRegex(ValueError, "wrong revision"):
            revise(text, patch, 2)

    def test_side_stories_last(self):
        with self.assertRaisesRegex(ValueError, "premature layout"):
            assemble(BOOK, 7, final=True)
        core = paragraphs(assemble(BOOK)["recit.md"])
        final = assemble(BOOK, final=True)
        full = paragraphs(final["recit.md"])
        self.assertEqual(core, {k: full[k] for k in core})
        self.assertEqual(final["recit.md"].count("### Détour"), 5)
        for name, payload in final.items():
            self.assertEqual((BOOK / name).read_bytes(), payload.encode())
        rows = list(csv.DictReader(io.StringIO(final["matrice.csv"])))
        self.assertEqual(set(full), {r["passage"] for r in rows})

    def test_limit_applies_to_one_use(self):
        rows = list(csv.DictReader(io.StringIO(assemble(BOOK, 6)["matrice.csv"])))
        data = {(r["fragment"], r["passage"]): r for r in rows}
        customs = data["PT-F151", "N01"]
        prince = data["PT-F151", "C2-04"]
        self.assertEqual(customs["borne_assertion"], prince["borne_assertion"])
        self.assertNotEqual(customs["limite"], prince["limite"])
        self.assertIn("Henri", prince["limite"])
        self.assertNotIn("galion", data["PT-F090", "D3-09"]["limite"])
        self.assertIn("Ibn Idari", data["PT-F146", "A1-06"]["limite"])
        self.assertIn("Sinédrio", data["PT-F113", "D3-08"]["limite"])
        final = list(csv.DictReader(io.StringIO(assemble(BOOK, final=True)["matrice.csv"])))
        departure = next(x for x in final if x["fragment"] == "PT-F169")
        self.assertNotIn("hôpital", departure["apport"])
        self.assertIn("quittent", departure["apport"])

    def test_complete_local_sources(self):
        fragments = set()
        sources = set()
        for n in range(1, 9):
            packet = source_packet(BOOK, n)
            fragments.update(f["id"] for f in packet["fragments"])
            sources.update(r["source"] for r in packet["accès"])
        self.assertEqual(len(fragments), 367)
        self.assertEqual(len(sources), 407)
