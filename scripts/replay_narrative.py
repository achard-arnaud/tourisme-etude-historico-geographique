"""Rejouer les révisions d'une édition depuis ses paragraphes et preuves épinglés."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edition_review import check_edition
from reader_recovery import check, sha, validate_use


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def index(rows):
    result = {x["id"]: x for x in rows}
    check(len(result) == len(rows), "duplicate ID")
    return result


def replay(out, until=8, core=False, reviewed=False):
    check(1 <= until <= 8 and (until == 8 or (core and not reviewed)), "partial edition")
    cfg = read(out / "edition.json")
    project = out.parents[1]
    for name, signature in cfg["inputs"].items():
        check(sha(project / name) == signature, "changed input " + name)
    original = project / cfg["base"]
    pieces = {}
    sides = {}
    side_ids = {}
    for part in cfg["parts"]:
        for chapter in read(original / "parties" / part)["chapters"]:
            keys = []
            for n, para in enumerate(chapter["paragraphs"], 1):
                key = f'{chapter["id"]}-{n:02}'
                check(key not in pieces, "duplicate paragraph")
                pieces[key] = para
                keys.append(key)
            if "side_story" in chapter:
                sides[chapter["id"]] = keys
                side_ids[chapter["id"]] = chapter["side_story"]
    evidence = index(read(project / cfg["evidence"])["fragments"])
    with (original / "matrice.csv").open(encoding="utf-8") as src:
        old = list(csv.DictReader(src))
    lookup = {r["fragment"]: r for r in old}
    reserve = read(original / "edition.json")["reserve"]
    check(set(lookup).isdisjoint(reserve) and set(lookup) | set(reserve) == set(evidence), "inventory")
    delayed = {key for group in sides.values() for key in group}
    chapters = []
    changes = []
    graph = []
    limits = {}
    links = {}
    passes = [(n, f"passes/{n:02}.json") for n in range(1, until + 1)]
    if (not core or reviewed) and cfg.get("review"):
        passes.append((8, cfg["review"]))
    for number, filename in passes:
        patch = read(out / filename)
        if "reopens" in patch:
            check(changes[-1]["sha256"] == patch["reopens"], "wrong revision to reopen")
            for key, refs in patch.get("correct_refs", {}).items():
                check(key in pieces and refs, "invalid correction")
                pieces[key]["refs"] = refs
            for key, update in patch.get("correct_echoes", {}).items():
                check(key in links and update.strip(), "unknown echo")
                links[key]["mechanism"] = update
        check(patch["pillar"] == number, "pass order")
        if number == 1:
            chapters = patch["chapters"]
        used = [k for c in chapters for k in c["order"]]
        check(len(used) == len(set(used)) and set(used) == pieces.keys() - delayed, "lost paragraph")
        for key, replacements in patch["edits"].items():
            check(key in used, "unknown edit")
            for before, after in replacements:
                text = pieces[key]["text"]
                check(text.count(before) == 1 and before != after, "stale edit " + key)
                pieces[key]["text"] = text.replace(before, after)
        limits.update(patch.get("limits", {}))
        if "echoes" in patch:
            links = read(out / patch["echoes"])
            check(links.keys() == {r["passage"] for r in old} - delayed, "missing echoes")
            check(all(link["echo"] in used and link["echo"] != k and link["mechanism"].strip()
                      for k, link in links.items()), "bad echo")
        for fid, source in patch.get("restore", {}).items():
            check(fid in reserve and fid not in read(project / "00_method/reprise.json")["exceptions"],
                  "unreviewed reinstatement")
            atom = evidence[fid]
            check(source["id"] == atom["source_id"] and source["reason"].strip(), "wrong source")
            lookup[fid] = dict(url=source["url"], limite=source["limit"], assertion=atom["claim_id"])
            del reserve[fid]
        for source, target, refs in patch.get("moves", []):
            check(source in used and target in used, "bad reference transfer")
            for fid in refs:
                pieces[source]["refs"].remove(fid)
                if fid not in pieces[target]["refs"]:
                    pieces[target]["refs"].append(fid)
        for item in patch["add"]:
            key = item["id"]
            pos = item["after"]
            check(key not in pieces and pos in used, "invalid insertion " + key)
            order = next(c["order"] for c in chapters if pos in c["order"])
            order.insert(order.index(pos) + 1, key)
            refs = list(item["refs"])
            for atom in item["atoms"]:
                fid = atom["id"]
                check(fid not in evidence and digest(atom["excerpt"]) == atom["sha256"], "invalid atom")
                check(atom["claim_id"] not in {f["claim_id"] for f in evidence.values()}, "duplicate assertion")
                evidence[fid] = atom
                refs.append(fid)
                graph.append(dict(source=atom["source_id"], fragment=fid, assertion=atom["claim_id"],
                                  pillar=f"HIL-{number:02}", mechanism=item["mechanism"],
                                  passage=key, echo=item["echo"], scope=atom["scope"], limit=atom["limit"]))
            check(refs and item["echo"] in used and item["mechanism"], "unlinked contribution")
            pieces[key] = dict(text=item["text"], refs=refs, echo=item["echo"], mechanism=item["mechanism"],
                               pillar=f"HIL-{number:02}", question=item["question"])
            used.append(key)
        check(patch["add"] and patch["decision"], "empty pass")
        changes.append(dict(revision=filename, pillar=number, order=[k for c in chapters for k in c["order"]], edited=list(patch["edits"]),
                            added=[i["id"] for i in patch["add"]],
                            sha256=digest(encode([(c["title"], [(k, pieces[k]) for k in c["order"]])
                                                  for c in chapters]))))
    blocks = ["# " + cfg["title"], "[Sources et preuves](matrice.csv)"]
    routes = cfg["routes"]
    side_at = {}
    figures = {}
    if not core:
        layout = read(out / "montage.json")
        check(layout["core"] == changes[-1]["sha256"], "core changed after freeze")
        check(layout["sides"].keys() == sides.keys(), "side inventory")
        used = changes[-1]["order"]
        for sid, story in layout["sides"].items():
            check(story["id"] == side_ids[sid], "wrong side ID")
            anchor = story["after"]
            check(anchor in used and anchor not in side_at and used.index(story["return"]) == used.index(anchor)+1,
                  "lost landing")
            side_at[anchor] = (story, sides[sid])
            for key in sides[sid]:
                pieces[key].update(echo=story["return"], mechanism=story["mechanism"])
            for key, atom in story.get("evidence", {}).items():
                fid = atom["id"]
                check(key in sides[sid] and fid not in evidence and digest(atom["excerpt"]) == atom["sha256"],
                      "bad side evidence")
                check(atom["claim_id"] not in {f["claim_id"] for f in evidence.values()}, "duplicate assertion")
                pieces[key]["refs"].append(fid)
                lookup[fid] = dict(question=atom["question"], pilier_piece=atom["pillar"])
                evidence[fid] = atom
                graph.append(dict(source=atom["source_id"], fragment=fid, assertion=atom["claim_id"],
                                  pillar=atom["pillar"], mechanism=story["mechanism"], passage=key,
                                  echo=story["return"], scope=atom["scope"], limit=atom["limit"]))
            for key, text in story["texts"].items():
                check(key in sides[sid], "wrong side")
                pieces[key]["text"] = text
        figures = layout["figures"]
        check(figures.keys() <= set(used), "unplaced figure")
    rows = []
    seen = set()
    for c in chapters:
        blocks.append("## " + c["title"])
        for anchor in c["order"]:
            group = [anchor]
            if anchor in side_at:
                story, keys = side_at[anchor]
                group += keys
            for key in group:
                if key != anchor and key == keys[0]:
                    blocks.append("### Détour · " + story["title"])
                p = pieces[key]
                check(key not in seen and p["text"].strip(), "invalid paragraph")
                seen.add(key)
                blocks.extend([f'<a id="{key}"></a>', p["text"]])
                for fid in p["refs"]:
                    atom = evidence[fid]
                    legacy = lookup.get(fid, {})
                    q = p.get("question", legacy.get("question"))
                    route = routes[q]
                    echo = p.get("echo", route["return"] if key != route["return"] else route["home"])
                    mechanism = p.get("mechanism", route["mechanism"])
                    if key in links:
                        echo = links[key]["echo"]
                        mechanism = links[key]["mechanism"]
                    limit = limits.get(fid) or atom.get("interpretive_limit") or atom.get("limit", legacy.get("limite"))
                    claim = legacy.get("assertion", atom["claim_id"])
                    validate_use(atom, reserve, claim_id=claim, context=p["text"], objection=limit)
                    rows.append([atom["source_id"], atom.get("url", legacy.get("url")), atom["locator"],
                                 fid, claim, q, p.get("pillar", legacy.get("pilier_piece")), mechanism, key,
                                 echo, atom["scope"], limit])
            if anchor in side_at:
                blocks.append("### " + story["resume"])
            if anchor in figures:
                blocks.append(figures[anchor])
    if not core:
        check(seen == pieces.keys(), "lost passage")
        check({r[3] for r in rows} == evidence.keys() - reserve.keys(), "lost evidence")
        for route in routes.values():
            check(route["home"] != route["return"] and all(k in seen for k in
                  (route["home"], route["return"])), "broken route")
        check(all(all(r) for r in rows), "incomplete matrix")
        check(all(r[9] in seen and r[9] != r[8] for r in rows), "invalid echo")
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow("source url repère fragment assertion question pilier mécanisme passage rappel apport limite".split())
    writer.writerows(rows)
    return {"recit.md": "\n\n".join(blocks) + "\n", "matrice.csv": table.getvalue(),
            "reserves.json": encode(reserve), "graphe.json": encode(graph), "journal.json": encode(changes)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("edition", type=Path)
    cli.add_argument("--until", type=int, choices=range(1, 9), default=8)
    cli.add_argument("--core", action="store_true")
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--reviewed", action="store_true", help="include post-freeze revision")
    cli.add_argument("--export", type=Path, help="new directory for core only")
    args = cli.parse_args()
    directory = args.edition.resolve()
    project = directory.parents[1]
    if args.core:
        if args.write or not args.export:
            cli.error("--core requires --export NEW_DIRECTORY and forbids --write")
    elif args.export or args.reviewed:
        cli.error("--export and --reviewed are for --core")
    outputs = replay(directory, args.until, args.core, args.reviewed)
    if args.core:
        directory = args.export
        directory.mkdir()
    else:
        pin = read(project / "00_method/review_r37.json")
        canonical = read(project / "00_method/output_state.json")["canonical_markdown"]
        check_edition(project, directory, pin,
                      {**outputs, "edition.json": (directory / "edition.json").read_bytes().decode()},
                      project / canonical, verify_only=not args.write)
        if not args.write:
            check(sha(directory / pin["pdf"]) == pin["pdf_sha256"], "changed PDF")
    for name, content in outputs.items():
        path = directory / name
        if args.write or args.core:
            path.write_bytes(content.encode())
        else:
            check(path.read_bytes() == content.encode(), "stale " + name)
    print(digest(outputs["recit.md"]), len(outputs["recit.md"].split()), "mots avec balisage")
