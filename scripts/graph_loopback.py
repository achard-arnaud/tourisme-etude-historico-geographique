#!/usr/bin/env python3
"""Compare a bounded review against one graph-light snapshot without modifying it."""
import argparse
import json
from pathlib import Path
import re

from audit_source_coverage import audit
from evidence_inventory import files, ids, index, required, rows
from lineage_run import digest, encode, read
from voyage_identity import Once, checked_path, read_json

SAFETY = {"automatic_mutations": False, "automatic_promotion": False, "candidate_approval": False}
MODULES = ("graph_loopback.py", "audit_source_coverage.py", "evidence_inventory.py",
           "lineage_run.py", "voyage_identity.py", "audit_reader_lineage.py")


def load_graph(project, inputs):
    def records(pattern):
        paths = files(project / "04_graph", pattern)
        if not paths:
            raise ValueError(f"missing graph file: {pattern}")
        result = []
        for path in paths:
            raw = read(path)
            inputs[path.relative_to(project).as_posix()] = digest(raw)
            result.extend(read_json(line) for line in raw.splitlines() if line.strip())
        return result

    nodes = index(records("nodes*.jsonl"), lambda item: required(item, "id"), "node")
    edges = index(records("edges*.jsonl"),
                  lambda item: tuple(required(item, key) for key in ("from", "relation", "to")), "edge")
    return nodes, edges


def hil_note(project, hil, *, allow_lecture=False):
    if not re.fullmatch(r"HIL-[\w-]+", hil):
        raise ValueError("invalid HIL")
    root = project / "02_hil"
    folders = [p for p in (root / hil, *files(root, hil + "_*")) if checked_path(p).is_dir()]
    if len(folders) > 1:
        raise ValueError(f"ambiguous HIL note: {hil}")
    if folders:
        for name in (("questions.md", "lecture.md") if allow_lecture else ("questions.md",)):
            note = checked_path(folders[0] / name)
            if note.is_file():
                return note
    raise ValueError(f"missing HIL note: {hil}")


def register_context(project, focus, claims, inputs):
    """Keep editorial questions separate from bounded, claim-specific probes."""
    root = checked_path(project / "08_questions")
    paths = files(root, "question_register*.json") if root.is_dir() and focus else []
    if not paths:
        return []
    arcs = {}
    for key, sha in inputs.items():
        if not Path(key).match("01_arcs/*/claims/*.json"):
            continue
        raw = read(project / key)
        if digest(raw) != sha:
            raise ValueError("claim changed during question review")
        cid = required(read_json(raw), "id")
        if cid in focus:
            arcs.setdefault(Path(key).parts[1], set()).add(claims[cid]["hil"])
    records = []
    for path in paths:
        raw = read(path)
        inputs[path.relative_to(project).as_posix()] = digest(raw)
        for item in rows(read_json(raw), path.name):
            arc, hil = item.get("arc"), item.get("hil")
            # Older registers also carry topic lists or omit the pillar.
            if not isinstance(arc, str) or arc not in arcs or not isinstance(hil, str) or not hil.startswith("HIL-"):
                continue
            note = hil_note(project, required(item, "hil"), allow_lecture=True)
            inputs[note.relative_to(project).as_posix()] = digest(read(note))
            records.append({**item, "hil_in_focused_arc": hil in arcs[arc], "test_status": "not_run"})
    return list(index(records, lambda q: required(q, "id"), "registered question").values())


def questions_for(plan, project, focus, claims, inputs):
    questions = []
    for item in rows(plan.get("questions"), "questions"):
        cid = required(item, "claim_id")
        hil = required(item, "hil")
        if cid not in focus or claims[cid]["hil"] != hil or not re.fullmatch(r"HIL-[\w-]+", hil):
            raise ValueError("question outside focused HIL or claim")
        path = hil_note(project, hil)
        inputs[path.relative_to(project).as_posix()] = digest(read(path))
        fields = ("question", "mechanism", "alternative", "falsifier", "stop")
        question = {key: required(item, key) for key in fields}
        bound = item.get("max_sources")
        if type(bound) is not int or bound <= 0:
            raise ValueError("expected a positive collection bound")
        questions.append({**question, "claim_id": cid, "hil": hil, "max_sources": bound,
                          "test_status": "not_run", "status": "candidate_not_applied"})
    return questions


def evidence_key(fragment, edition_sha):
    # Labels and reviewers belong to the activity, not the unit of evidence.
    fields = ("claim_id", "source_id", "version", "locator", "sha256", "scope", "period", "stance")
    return digest(encode([edition_sha, *[fragment[k] for k in fields]]))


def diagnose(report, nodes, edges, targets, selected, agent):
    claims, sources = report["claims"], report["sources"]
    # This pilot follows explicit nodes and local claims. Other endpoint types need
    # the existing graph_link_audit resolution gate before any editorial use.
    known = nodes.keys() | claims.keys()
    connected, linked, used, missing = set(), set(), set(), set()
    unresolved, unknown_claims = set(), set()
    untagged, unsupported, proposals, unmatched = [], [], [], []
    readings = {(sid, r["version"]): r for sid, source in sources.items() for r in source["readings"]}
    links = set()
    examined = set(selected)
    for (start, relation, end), edge in sorted(edges.items()):
        endpoints = {start, end}
        tags = set(ids(edge, "claim_ids"))
        if not ((targets | selected) & endpoints or selected & tags):
            continue
        shape = [start, relation, end]
        refs = set(ids(edge, "source_ids"))
        connected.update(endpoints)
        linked.update(tags | (endpoints & claims.keys()))
        examined.update(tags & claims.keys())
        used.update(refs)
        unresolved.update(endpoints - known)
        unknown_claims.update(tags - claims.keys())
        if not tags:
            untagged.append(shape)
        matched, matched_sources = set(), set()
        if endpoints <= known and tags <= claims.keys() and refs <= sources.keys():
            for cid in sorted(tags):
                claim = claims[cid]
                if claim["status"] != "candidate" or claim["missing_sources"]:
                    continue
                for fid in claim["fragment_ids"]:
                    frag = report["fragments"][fid]
                    sid = frag["source_id"]
                    if frag["gaps"] or frag["stance"] != "supports" or sid not in refs:
                        continue
                    reading = readings[sid, frag["version"]]
                    matched.add(cid)
                    matched_sources.add(sid)
                    links.add(digest(encode([shape, evidence_key(frag, reading["edition_sha256"])])))
                    proposals.append({"status": "candidate_not_applied", "edge": shape,
                                      "claim_id": cid, "type": claim["type"], "fragment_id": fid,
                                      "source_id": sid, "version": frag["version"], "locator": frag["locator"],
                                      "excerpt_sha256": frag["sha256"], "edition_sha256": reading["edition_sha256"],
                                      "reading_agent": reading["agent"], "read_at": reading["read_at"],
                                      "auditor": agent, "activity": "review_claim_fragment_for_edge",
                                      "relation_reviewed": False})
        if not tags or tags - matched:
            unsupported.append(shape)
        if refs - matched_sources:
            unmatched.append({"edge": shape, "source_ids": sorted(refs - matched_sources)})
    for cid in examined:
        used.update(claims[cid]["source_ids"])
    missing.update(used - sources.keys())
    fragments = {fid: value for fid, value in report["fragments"].items() if value["claim_id"] in examined}
    structural = {"isolated_nodes": sorted(targets - connected), "isolated_claims": sorted(selected - linked),
                  "unresolved_endpoints": sorted(unresolved), "missing_sources": sorted(missing),
                  "unknown_claims": sorted(unknown_claims), "edges_without_claims": untagged}
    evidence = {"fragments": fragments, "edges_without_fragments": unsupported,
                "unmatched_edge_sources": unmatched,
                "unreciprocated": {cid: claims[cid]["unreciprocated"] for cid in sorted(examined)
                                    if claims[cid]["unreciprocated"]},
                "unread_sources": sorted(sid for sid in used & sources.keys()
                                         if not any(r["status"] == "read" for r in sources[sid]["readings"])),
                "contested_claims": sorted(cid for cid in examined if claims[cid]["status"] == "contested")}
    objections = {}
    for frag in fragments.values():
        if frag["stance"] == "contradicts":
            reading = readings[frag["source_id"], frag["version"]]
            objections[evidence_key(frag, reading["edition_sha256"])] = frag["claim_id"]
    after = {"claims": {cid: claims[cid]["status"] for cid in sorted(examined)},
             "candidate_links": sorted(links), "objections": objections}
    return structural, evidence, proposals, after


def predecessor(previous, expected, scope):
    if previous is None and expected is None:
        return None
    if not previous or not expected:
        raise ValueError("supply previous receipt and its expected SHA-256 together")
    raw = read(previous)
    record = read_json(raw)
    if (digest(raw) != expected or not isinstance(record, dict) or record.get("scope") != scope
            or record.get("attempt") != 1 or record.get("stop") is not None
            or any(record.get(k) is not False for k in SAFETY)):
        raise ValueError("changed scope, untrusted or exhausted receipt")
    state = record.get("after")
    if not isinstance(state, dict) or not isinstance(state.get("claims"), dict):
        raise ValueError("missing prior findings")
    ids(state, "candidate_links")
    if ("candidate_links" not in state or not isinstance(state.get("objections"), dict)
            or not all(isinstance(v, str) for v in state["objections"].values())):
        raise ValueError("missing prior links")
    return state


def review(project, plan, run_id, agent, evidence=None, catalog=None,
           previous=None, previous_sha256=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", run_id) or not agent.strip():
        raise ValueError("expected an explicit run and auditor")
    raw = read(plan)
    plan = read_json(raw)
    if not isinstance(plan, dict) or plan.get("schema_version") != 1 or not isinstance(plan.get("focus"), dict):
        raise ValueError("invalid review plan")
    targets = set(ids(plan["focus"], "nodes"))
    selected = set(ids(plan["focus"], "claims"))
    if not targets and not selected:
        if previous is not None or previous_sha256 is not None:
            raise ValueError("cannot drop the focus during a retry")
        return {**SAFETY, "status": "no_change", "reason": "no explicit IDs"}
    project = checked_path(project)
    result = audit(project, evidence, catalog)
    if (plan.get("inventory_sha256") != result["inventory_sha256"]
            or "case_id" not in plan or plan["case_id"] != result["case_id"]):
        raise ValueError("plan does not match the case and inventory")
    inputs = dict(result["inputs"])
    nodes, edges = load_graph(project, inputs)
    unknown = (targets - nodes.keys()) | (selected - result["claims"].keys())
    if unknown:
        raise ValueError(f"unknown focus IDs: {sorted(unknown)}")
    questions = questions_for(plan, project, selected, result["claims"], inputs)
    registered = register_context(project, selected, result["claims"], inputs) if (project / "00_method/reprise.json").is_file() else []
    engine = {name: digest(read(Path(__file__).parent / name)) for name in MODULES}
    fixed = {name: sha for name, sha in inputs.items() if name not in ("evidence", "catalog")}
    scope = {"run_id": run_id, "case_id": result["case_id"], "snapshot_sha256": digest(encode(fixed)),
             "engine_sha256": digest(encode(engine)), "plan_sha256": digest(raw)}
    before = predecessor(previous, previous_sha256, scope)
    structural, findings, proposals, after = diagnose(result, nodes, edges, targets, selected, agent)
    withdrawn = sorted({cid for key, cid in before["objections"].items()
                        if key not in after["objections"]}) if before else []
    if withdrawn:
        # A missing objection is never a resolution. Stop the entire import.
        proposals = []
        after["candidate_links"] = []
        for cid in withdrawn:
            after["claims"][cid] = "contested"
    old = set(before["candidate_links"]) if before else set()
    new = set(after["candidate_links"])
    status = "evidence_regressed" if old - new or withdrawn else "candidate_evidence" if new - old else "no_new_evidence"
    stop = None
    if before is not None:
        stop = "repeated_blockage" if before == after and not new else "attempt_limit"
    return {**SAFETY, "schema_version": 1, "scope": scope, "inputs": inputs, "engine": engine,
            "attempt": 2 if before is not None else 1, "agent": agent, "focus": plan["focus"],
            "previous_sha256": previous_sha256, "status": status, "stop": stop,
            "structural": structural, "evidence": findings, "questions": questions, "proposals": proposals,
            **({"registered_questions": registered} if registered else {}),
            "withdrawn_objections": withdrawn,
            "before": before, "after": after, "checks_run": ["source_coverage", "explicit_endpoints",
                                                            "claim_source_fragment_join", "snapshot_binding"],
            "historical_review": "not_run"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("project", "plan", "catalog", "evidence", "previous"):
        parser.add_argument(f"--{key}", type=Path, action=Once, required=key in ("project", "plan"))
    for key in ("run-id", "agent", "previous-sha256"):
        parser.add_argument(f"--{key}", action=Once, required=key != "previous-sha256")
    try:
        result = review(**vars(parser.parse_args()))
    except (ValueError, OSError) as exc:
        print(json.dumps({**SAFETY, "status": "blocked", "reason": str(exc)}))
        return 2
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
