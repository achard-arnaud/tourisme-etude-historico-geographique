"""Mutation tests for the shared opt-in historical reader."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "examples/portugal_norte"
sys.path.insert(0, str(ROOT / "scripts"))
from reader_recovery import validate_use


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
