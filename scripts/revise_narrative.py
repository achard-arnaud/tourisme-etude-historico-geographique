"""Rebuild cumulative chapter reviews, then (and only then) incorporate side stories."""
import argparse
import csv
import io
import re
from pathlib import Path

from replay_narrative import read, encode, digest, check, replay, sha


PARA = re.compile(r'<a id="([^"]+)"></a>\n\n([^\n]+)')


def paragraphs(text):
    pairs = PARA.findall(text)
    check(len(pairs) == text.count('<a id=') == len(dict(pairs)) > 0, "paragraph inventory")
    return dict(pairs)


def replace(text, edits):
    old = paragraphs(text)
    check(edits.keys() <= old.keys(), "unknown paragraph")
    for key, new in edits.items():
        check(new.strip() and new != old[key] and "\n" not in new and "<" not in new, "invalid edit " + key)
    return PARA.sub(lambda m: '<a id="' + m[1] + '"></a>\n\n' + edits.get(m[1], m[2]), text)


def revise(text, patch, n):
    check(patch["hil"] == n and patch["avant"] == digest(text), "stale checkpoint")
    chapters = re.findall("^## (.+)$", text, re.M)
    check(len(chapters) == len(patch["ecarts"]) and all(x.strip() for x in patch["ecarts"]), "chapter review")
    check(patch["bilan"].strip() and patch["textes"], "no editorial delta")
    result = replace(text, patch["textes"])
    check(patch["apres"] == digest(result), "wrong revision")
    return result


def table(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def verify_dossier(out, patch, n):
    def records(filename):
        with (out / filename).open(encoding="utf-8") as handle:
            return [r for r in csv.DictReader(handle) if str(n) in r["piliers"].split(",")]
    sources = records("sources.csv")
    fragments = records("collation.csv")
    packet = patch["dossier"]
    check(sorted(r["source"] for r in sources) == packet["sources"], "incomplete sources")
    check(sorted(r["fragment"] for r in fragments) == packet["fragments"], "incomplete fragments")
    claims = {r["assertion"] for r in fragments}
    for path in (out.parents[1] / "01_arcs").glob("*/claims/*.json"):
        claim = read(path)
        if claim["hil"] == f"HIL-{n:02}":
            claims.add(claim["id"])
    check(sorted(claims) == packet["assertions"], "incomplete claims")
    accessible = {r["source"] for r in sources if r["sha256"] and r["accès"] in ("pdf", "web")}
    for item in patch["preuves"]:
        if item.get("nature") == "notice":
            registry = read(out.parents[1] / "05_sources/source_register.json")
            check(any(x["id"] == item["source"] and x["scope"] == item["extrait"]
                      and x.get("field_file") == item["repère"] and item["assertion"] in x["claims_supported"]
                      and x["id"] in packet["sources"] and item["url"] == "urn:field:" + x["field_file"]
                      for x in registry if x.get("field_file")), "unsupported field note")
            continue
        check(item["source"] in accessible, "unverified source")
        check(any(r["source"] == item["source"] and r["url"] == item["url"].split("#")[0]
                  for r in sources), "unmatched URL")


def source_packet(out, n):
    """Expose the complete local records for a pass, including unused claims."""
    project = out.parents[1]
    packet = read(out / f"passes/{n:02}.json")["dossier"]
    registry = {}
    for path in sorted((project / "05_sources").glob("source_register*.json")):
        registry.update({r["id"]: r for r in read(path)})
    claims = {path.stem: read(path) for path in (project / "01_arcs").glob("*/claims/*.json")}
    base = project / read(project / "00_method/review_r37.json")["directory"]
    atoms = read(project / read(base / "edition.json")["evidence"])["fragments"]
    for path in [*sorted((base / "passes").glob("*.json")), base / "revue.json"]:
        for passage in read(path)["add"]:
            atoms.extend(passage["atoms"])
    for story in read(base / "montage.json")["sides"].values():
        atoms.extend(story.get("evidence", {}).values())
    by_id = {a["id"]: a for a in atoms}
    selected = [by_id[key] for key in packet["fragments"]]
    with (out / "collation.csv").open(encoding="utf-8") as file:
        ledger = {r["fragment"]: r for r in csv.DictReader(file)}
    for a in selected:
        row = ledger[a["id"]]
        check(a["source_id"] == row["source"] and a["claim_id"] == row["assertion"]
              and digest(a["excerpt"]) == row["extrait_sha256"], "changed fragment " + a["id"])
    with (out / "sources.csv").open(encoding="utf-8") as file:
        access = [r for r in csv.DictReader(file) if r["source"] in packet["sources"]]
    return {"accès": access,
            "notices": [registry[k] for k in packet["sources"] if k in registry],
            "assertions": [claims[k] for k in packet["assertions"] if k in claims],
            "fragments": selected}


def contextualize(project, rows, objections):
    """Preserve inherited source notes separately from claim and passage boundaries."""
    registry = {}
    for path in sorted((project / "05_sources").glob("source_register*.json")):
        registry.update({r["id"]: r for r in read(path)})
    claims = {path.stem: read(path) for path in (project / "01_arcs").glob("*/claims/*.json")}
    found = set()
    for row in rows:
        key = row["fragment"] + "/" + row["passage"]
        claim = claims.get(row["assertion"])
        bound = claim["bounded_by"] if claim else row["limite"]
        source = registry.get(row["source"])
        row["notice_historique"] = (source.get("limitations") if source else None) or "Voir le repère de la pièce."
        row["borne_assertion"] = bound
        if key in objections:
            found.add(key)
            row["limite"] = objections[key]
        elif claim and row["limite"] == row["notice_historique"]:
            row["limite"] = bound
    check(found == objections.keys(), "orphan objection")


def assemble(out, until=8, *, final=False):
    project = out.parents[1]
    pin = read(project / "00_method/review_r37.json")
    base = project / pin["directory"]
    check(sha(base / "edition.json") == pin["manifest_sha256"], "base manifest")
    approved = (base / pin["manuscript"]).read_text(encoding="utf-8")
    check(digest(approved) == pin["sha256"], "approved manuscript")
    original = replay(base, core=True, reviewed=True)
    text = original["recit.md"]
    proof = []
    objections = {}
    history = []
    for n in range(1, until + 1):
        patch = read(out / f"passes/{n:02}.json")
        verify_dossier(out, patch, n)
        text = revise(text, patch, n)
        objections.update(patch.get("objections", {}))
        history.append(dict(run=f"PT-R{38+n}", hil=n, avant=patch["avant"], apres=patch["apres"],
                            passages=list(patch["textes"]), bilan=patch["bilan"]))
        for item in patch["preuves"]:
            check(item["passage"] in patch["textes"] and item["pilier"] == f"HIL-{n:02}", "unlinked proof")
            check(digest(item["extrait"]) == item["sha256"] and item["extrait"].strip(), "bad excerpt")
            proof.append(item)
    rows = list(csv.DictReader(io.StringIO(original["matrice.csv"])))
    if final:
        check(until == 8, "premature layout")
        layout = read(out / "montage.json")
        check(layout["gel"] == digest(text), "different frozen core")
        core = paragraphs(text)
        all_text = paragraphs(approved)
        stories = read(base / "montage.json")["sides"]
        check(layout["detours"].keys() == stories.keys(), "missing side")
        edits = {k: v for k, v in core.items() if v != all_text[k]}
        for key, story in stories.items():
            side = layout["detours"][key]
            check(side["accueil"] == story["after"] and side["retour"] == story["return"], "landing")
            keys = list(all_text)
            span = keys[keys.index(side["accueil"])+1:keys.index(side["retour"])]
            check(span and all(k.startswith(key + "-") and k not in core for k in span), "bad side span")
            check(side["textes"] and side["textes"].keys() <= set(span), "side edits outside span")
            edits.update(side["textes"])
        text = replace(approved, edits)
        result = paragraphs(text)
        check({k: result[k] for k in result if k in core} == core, "core changed")
        check([k for k in result if k in core] == list(core), "reordered core")
        check(sha(base / "matrice.csv") == read(base / "edition.json")["outputs"]["matrice.csv"], "old matrix")
        rows = list(csv.DictReader((base / "matrice.csv").read_text(encoding="utf-8").splitlines(True)))
    ids = set(paragraphs(text))
    existing = {r["fragment"] for r in rows}
    assertions = {r["assertion"] for r in rows}
    for item in proof:
        check(item["fragment"] not in existing and item["assertion"] not in assertions, "duplicate proof")
        existing.add(item["fragment"])
        assertions.add(item["assertion"])
        rows.append({k: item[k] for k in rows[0]})
    if objections:
        contextualize(project, rows, objections)
    check(all(all(r.values()) and r["passage"] in ids for r in rows), "incomplete proof")
    if final:
        # A landing is shared by the story. A specific fact may have a closer echo.
        by_use = {(r["fragment"], r["passage"]): r for r in rows}
        for key, edits in layout["emplois"].items():
            pair = tuple(key.split("/"))
            check(pair in by_use and edits.keys() <= {"rappel", "mécanisme", "apport", "repère"}
                  and all(edits.values()), "invalid use review")
            by_use[pair].update(edits)
        check(all(r["rappel"] in ids and r["rappel"] != r["passage"] for r in rows), "invalid echo")
    outputs = {"recit.md": text, "journal.json": encode(history), "matrice.csv": table(rows)}
    if final:
        outputs["graphe.json"] = encode(proof)
    return outputs


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("edition", type=Path)
    cli.add_argument("--dossier", type=int, choices=range(1, 9), help="print the local source packet")
    cli.add_argument("--until", type=int, choices=range(1, 9))
    cli.add_argument("--export", type=Path, help="new directory only")
    args = cli.parse_args()
    edition = args.edition.resolve()
    if args.dossier:
        if args.until or args.export:
            cli.error("--dossier is a separate read-only operation")
        print(encode(source_packet(edition, args.dossier)), end="")
        raise SystemExit(0)
    outputs = assemble(edition, args.until or 8, final=args.until is None)
    if args.until is None:
        project = edition.parents[1]
        review = read(project / "00_method/review_r47.json")
        check(edition == project / review["directory"], "wrong edition")
        for name, signature in review["files"].items():
            actual = digest(outputs[name]) if name in outputs else sha(edition / name)
            check(actual == signature, "changed release file " + name)
    if args.export:
        args.export.mkdir()
        if args.until is None:
            import shutil
            shutil.copytree(edition / "figures", args.export / "figures")
    for name, payload in outputs.items():
        if args.export:
            (args.export / name).write_bytes(payload.encode())
        else:
            check((args.edition / name).read_bytes() == payload.encode(), "stale " + name)
    print(digest(outputs["recit.md"]), len(paragraphs(outputs["recit.md"])), "paragraphs")
