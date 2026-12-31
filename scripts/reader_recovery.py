"""Join a pinned source inventory to the narrative packets for opted-in projects.

Keep field notes as research triggers. A valid join is not a factual approval.
"""
import hashlib
import json
from pathlib import Path


def check(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scaffold_gaps(project, questions):
    contract = project / "00_method/reprise.json"
    if not contract.exists():
        return {}
    spec = json.loads(contract.read_text(encoding="utf-8"))
    inputs = spec["field_notes"]
    root = project / "08_questions"
    files = {}
    for path in root.rglob("*"):
        check(not path.is_symlink(), "linked field note: " + path.name)
        if path.name == ".gitkeep" and path.stat().st_size == 0:
            continue
        if path.is_file() and not (path.parent == root and path.match("question_register*.json")):
            files[path.relative_to(root).as_posix()] = path
    check(set(inputs) == set(files), "missing or unrouted field note")
    routes = {entry["id"]: dict(entry, inputs=[]) for entry in spec["gaps"]}
    known = {q["id"]: q for q in questions}
    check(len(routes) == len(spec["gaps"]) == len(questions) == len(known)
          and routes.keys() == known.keys(), "missing or duplicate question route")
    for name in sorted(inputs):
        row = inputs[name]
        check(sha(files[name]) == row["sha256"], "field note changed: " + name)
        if "reserve" in row:
            check(not row.get("target") and isinstance(row["reserve"], str)
                  and row["reserve"].strip(), "ambiguous or empty field reserve: " + name)
            continue
        check(row.get("target") in routes, "unresolved field note: " + name)
        routes[row["target"]]["inputs"].append(name)
    for k, row in routes.items():
        check(row["mechanism"] and row["insert"] and row["echo"] != row["act"]
              and row["echo"] in {s["act"] for s in routes.values()}, "missing return: " + k)
        row.update(arc=known[k]["arc"], hil=known[k]["hil"])
        check((project / "01_arcs" / row["arc"] / "ARC.md").exists(), "unknown arc: " + k)
    return {"edition": spec["edition"], "routes": list(routes.values())}


def join_evidence(project, ledger, shared, claims):
    """No newest-file heuristic, no read of a finished chapter in fresh mode."""
    config = project / "00_method/reprise.json"
    if not config.exists():
        return
    from audit_source_coverage import audit
    spec = ledger.json(config)
    pinned = spec["corpus"]
    def resolve(name):
        key = Path(pinned[name])
        check(key.name == str(key) and key.suffix == ".json", "invalid edition path")
        path = project / "05_sources" / key
        check(path.resolve().parent == (project / "05_sources").resolve(), "unconfined input")
        check(sha(path) == pinned[name + "_sha256"], "edition changed: " + name)
        return path
    evidence, catalog = resolve("evidence"), resolve("catalog")
    material = ledger.json(evidence)
    ledger.json(catalog)
    report = audit(project, evidence, catalog)
    check(len(material["fragments"]) == pinned["count"] > 0, "inventory lost fragments")
    by_id = {claim["id"]: claim for claim in claims}
    gaps = scaffold_gaps(project, shared["questions"])
    check(gaps == shared["story_scaffold"].get("recovery"), "rebuild stale scaffold")
    shared["routes"] = gaps["routes"]
    topics = {r["id"]: r["arc"] for r in shared["routes"]}
    shared["routing"] = {}
    shared["source_claims"] = by_id
    for row in material["fragments"]:
        fid, cid = row["id"], row["claim_id"]
        check(fid not in shared["fragments"], "duplicate fragment: " + fid)
        check(cid in by_id and not report["fragments"][fid]["gaps"], "invalid anchor: " + fid)
        check(cid in shared["sources"][row["source_id"]]["claims_supported"], "unreciprocated " + fid)
        shared["fragments"][fid] = dict(row, origin=pinned["evidence"],
            limit=shared["sources"][row["source_id"]]["limitations"],
            reading_status=spec.get("exceptions", {}).get(fid, "candidate"))
        shared["routing"].setdefault(by_id[cid]["arc"], set()).add(fid)
    for qid, fids in spec["retrieval"].items():
        check(qid in topics and fids and set(fids) <= shared["fragments"].keys(),
              "invalid retrieval: " + qid)
        shared["routing"].setdefault(topics[qid], set()).update(fids)
    check(topics.keys() == spec["retrieval"].keys(), "missing retrieval assignment")


def validate_use(fragment, exceptions, *, claim_id, context, objection):
    """Check a proposed use against its reviewed scope. This cannot judge meaning."""
    fid = fragment["id"]
    check(fid not in exceptions, "reserved fragment: " + fid)
    check(fragment.get("read") is True and claim_id and fragment.get("claim_id") == claim_id,
          "unread or unrelated claim: " + fid)
    values = (fragment.get("excerpt"), fragment.get("locator"), fragment.get("scope"),
              context, objection)
    check(all(isinstance(v, str) and v.strip() for v in values),
          "missing excerpt, locator, scope, context or objection: " + fid)
    check(len({" ".join(v.casefold().split()) for v in (values[0], context, objection)}) == 3,
          "verbatim, context and objection must be distinct: " + fid)
