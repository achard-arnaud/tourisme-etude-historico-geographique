#!/usr/bin/env python3
"""Read-only, per-project diagnostics. Never infer that a claim has been proved."""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path

from evidence_inventory import Inventory, ids, index, required
from lineage_run import digest, encode, read
from voyage_identity import Once, read_json

ROLES = {"canonical anchor", "specialist institutional anchor", "corroborating bridge", "lead"}
EDITION_FIELDS = {"source_id", "version", "kind", "language", "date", "access", "reproduction",
                  "period", "scope", "limits"}
TIERS = {"T0": {"primary", "artwork"}, "T1": {"scholarship"}, "T2": {"institutional"}}


def edition_key(row):
    return required(row, "source_id"), required(row, "version")


def missing(row, *fields):
    return [f"missing_{key}" for key in fields if not isinstance(row.get(key), str)
            or row[key].strip().casefold() in {"", "unknown", "non précisée", "unspecified"}]


def period(row):
    interval = row.get("period")
    if interval is None:
        return None
    if (not isinstance(interval, list) or len(interval) != 2 or
            not all(type(v) is int for v in interval) or interval[0] > interval[1]):
        raise ValueError("expected two ordered historical years")
    return interval


def source_row(inventory, sid, source):
    tier, role = source.get("tier"), source.get("anchor_role")
    gaps = []
    if tier != inventory.raw_tiers[sid] or (inventory.raw_roles[sid] == "lead" and role != "lead"):
        gaps.append("review_override")
    if not isinstance(tier, str) or tier not in ("T0", "T1", "T2", "T3", "T4", "T5"):
        raise ValueError(f"unknown tier: {sid}")
    if not isinstance(role, str) or role not in ROLES:
        gaps.append("review_role")
    if role == "specialist institutional anchor" and tier != "T2":
        gaps.append("review_tier")
    if tier in ("T3", "T4", "T5") or role == "lead":
        gaps.append("lead_only")
    return {"register": inventory.registers[sid], "raw_tier": inventory.raw_tiers[sid],
            "tier": tier, "raw_role": inventory.raw_roles[sid], "anchor_role": role,
            "claims_declared": ids(source, "claims_supported"),
            "readings": [], "gaps": gaps}


def assess_reading(edition, reading, source):
    edition_pin = digest(encode(edition))
    if reading.get("edition_sha256") != edition_pin:
        raise ValueError("edition changed since reading")
    if reading.get("status") not in ("read", "recommended", "secondary_result", "unread"):
        raise ValueError("invalid reading status")
    gaps = list(source["gaps"])
    gaps += missing(edition, "date", "language", "kind", "limits", "scope")
    gaps += missing(reading, "agent", "coverage", "tier_reason", "read_at")
    if "missing_read_at" not in gaps:
        date.fromisoformat(reading["read_at"])
    if not period(edition):
        gaps.append("missing_period")
    if reading["status"] != "read":
        gaps.append("not_read")
    if edition.get("access") != "permitted" or edition.get("reproduction") not in ("permitted", "restricted"):
        gaps.append("unknown_rights")
    kind = edition.get("kind")
    if not isinstance(kind, str) or kind not in TIERS.get(source["tier"], set()):
        gaps.append("review_tier")
    return {**{k: reading.get(k) for k in ("version", "status", "agent", "coverage", "read_at", "tier_reason")},
            "edition_sha256": edition_pin, "locators": ids(reading, "locators"),
            "gaps": sorted(set(gaps))}


def assess_fragment(fragment, claim, context, edition, reading):
    stance = fragment.get("stance")
    if stance not in ("supports", "contradicts", "context"):
        raise ValueError("unknown fragment stance")
    gaps = reading["gaps"] + missing(fragment, "locator", "scope", "excerpt")
    if fragment.get("read") is not True:
        gaps.append("fragment_not_read")
    if fragment.get("locator") not in reading["locators"]:
        gaps.append("outside_reading")
    excerpt = fragment.get("excerpt")
    if not isinstance(excerpt, str) or digest(excerpt.encode()) != fragment.get("sha256"):
        gaps.append("digest_mismatch")
    if not context or missing(claim, "type") or not claim["has_statement"]:
        gaps.append("missing_claim_context")
    if claim["type"] in ("question", "discarded_lead", "hypothesis"):
        gaps.append("not_an_assertion")
    if not context.get("scope") or any(d.get("scope") != context.get("scope") for d in (edition, fragment)):
        gaps.append("outside_scope")
    interval = period(context)
    for record in (fragment, edition):
        bound = period(record)
        if not interval or not bound:
            gaps.append("missing_period")
        elif not bound[0] <= interval[0] <= interval[1] <= bound[1]:
            gaps.append("outside_period")
    if edition.get("kind") == "artwork" and claim["type"] != "representation":
        gaps.append("representation_only")
    if fragment["source_id"] not in claim["source_ids"]:
        gaps.append("undeclared_source")
    if stance == "context":
        gaps.append("context_only")
    return {**{k: fragment.get(k) for k in ("source_id", "claim_id", "version", "locator",
                                          "sha256", "period", "scope", "stance")},
            "gaps": sorted(set(gaps)), "reproduction_allowed": False}


def audit(project, evidence=None, catalog=None):
    data = Inventory(project)
    sources = {sid: source_row(data, sid, row) for sid, row in data.sources.items()}
    claims = {cid: {"type": row.get("type"), "hil": row.get("hil"),
                    "has_statement": not missing(row, "claim") or not missing(row, "text"),
                    "source_ids": ids(row, "source_ids"), "fragment_ids": []}
              for cid, row in data.claims.items()}
    inputs = dict(data.inputs)
    fragments, readings = {}, {}
    if (evidence is None) != (catalog is None):
        raise ValueError("supply both --catalog and --evidence")
    if evidence is not None:
        raw, shared = read(evidence), read(catalog)
        packet = read_json(raw)
        if (not isinstance(packet, dict) or packet.get("schema_version") != 1
                or not data.case_id or packet.get("case_id") != data.case_id):
            raise ValueError("unscoped packet or wrong case_id")
        if packet.get("inventory_sha256") != data.fingerprint:
            raise ValueError("inventory changed since evidence capture")
        inputs.update(evidence=digest(raw), catalog=digest(shared))
        editions = index(read_json(shared), edition_key, "edition")
        if any(set(e) - EDITION_FIELDS for e in editions.values()):
            raise ValueError("invalid shared metadata")
        contexts = index(packet.get("claims"), lambda row: required(row, "id"), "claim context")
        if contexts.keys() - claims.keys():
            raise ValueError("unknown local claim")
        for key, item in index(packet.get("readings"), edition_key, "reading").items():
            sid, version = key
            if sid not in sources or key not in editions:
                raise ValueError(f"unknown source edition: {key}")
            reading = assess_reading(editions[key], item, sources[sid])
            readings[key] = reading
            sources[sid]["readings"].append(reading)
        for fid, item in index(packet.get("fragments"), lambda row: required(row, "id"), "fragment").items():
            key, cid = edition_key(item), required(item, "claim_id")
            if key not in readings or cid not in claims:
                raise ValueError(f"unbound fragment: {fid}")
            fragments[fid] = assess_fragment(item, claims[cid], contexts.get(cid, {}),
                                             editions[key], readings[key])
            claims[cid]["fragment_ids"].append(fid)
    for sid, source in sources.items():
        if not source["readings"]:
            source["gaps"].append("missing_reading")
        source["unmatched_claims"] = sorted(cid for cid in source["claims_declared"]
                                            if cid not in claims or sid not in claims[cid]["source_ids"])
    for cid, claim in claims.items():
        claim["missing_sources"] = sorted(set(claim["source_ids"]) - sources.keys())
        claim["unreciprocated"] = sorted(s for s in claim["source_ids"]
                                          if s in sources and cid not in sources[s]["claims_declared"])
        links = [fragments[f] for f in claim["fragment_ids"]]
        claim["status"] = "gap"
        if any(f["stance"] == "supports" and not f["gaps"] for f in links):
            claim["status"] = "candidate"
        if any(f["stance"] == "contradicts" for f in links):
            claim["status"] = "contested"
    return {"schema_version": 1, "case_id": data.case_id, "inputs": inputs,
            "inventory_sha256": data.fingerprint, "sources": sources, "claims": claims,
            "fragments": fragments, "promotions": [],
            "summary": {"registers": len(set(data.registers.values())),
                        "tiers": Counter(s["tier"] for s in sources.values()),
                        "claims": Counter(c["status"] for c in claims.values())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", type=Path, action=Once, required=True)
    parser.add_argument("--evidence", type=Path, action=Once)
    parser.add_argument("--catalog", type=Path, action=Once)
    try:
        print(json.dumps(audit(**vars(parser.parse_args())), sort_keys=True, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
