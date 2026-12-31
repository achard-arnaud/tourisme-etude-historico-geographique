"""Recompose the candidate from edited parts. No network or approval side effects."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
from collections import defaultdict

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "scripts"))
from build_drafting_packets import build_packets
from build_story_scaffold import build_scaffold
from evidence_coverage_contract import coverage_completeness
from reader_recovery import check, sha
from edition_review import check_review, check_edition

OUTPUT = P / "09_output"
OUT = OUTPUT / "porto_traversees"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def index(rows):
    by_id = {row["id"]: row for row in rows}
    check(len(by_id) == len(rows), "duplicate ID")
    return by_id


def draft_inputs(scaffold):
    """Check both readers independently, and compare the actual source decks."""
    result = {}
    packets = {}
    with tempfile.TemporaryDirectory() as work:
        for mode in ("from_scratch", "iterative"):
            path = Path(work) / mode
            build_packets(P, path, mode=mode)
            manifest = read(path / "manifest.json")
            decks = {Path(f).stem: read(path / f) for f in manifest["packet_paths"]}
            check(set(decks) == {a["arc"] for a in scaffold["arcs"]}, "missing packet")
            check(all(d["fragments"] for d in decks.values()), "empty packet")
            current = {key: sha_payload({k: d["evidence"][k] for k in ("fragments", "questions", "sources", "claims", "intakes")})
                       for key, d in decks.items()}
            if packets:
                check(current == result["from_scratch"]["digest"], "mode mismatch")
            else:
                check(all(not d["bootstrap"].get("reader_prose_loaded") for d in decks.values()), "prose leak")
            packets = decks
            result[mode] = {"digest": current, "counts": manifest["arc_summaries"]}
    return packets, result


def sha_payload(data):
    return hashlib.sha256(encode(data).encode()).hexdigest()


def validate_home(row, placement, chapters, pool):
    home, echo = placement["home"], placement["return"]
    check(home in chapters and echo in chapters and home[0] == row["act"]
          and home != echo and chapters[echo]["paragraphs"]
          and echo[0] == row["echo"] and placement["reading"].strip(), "broken return " + row["id"])
    found = {f for p in chapters[home]["paragraphs"] for f in p["refs"]}
    check(found.intersection(pool), "insertion without selected evidence " + row["id"])


def compose():
    spec = read(P / "00_method/reprise.json")
    check(sha(P / spec["baseline"]) == spec["baseline_sha256"], "baseline changed")
    scaffold = build_scaffold(P)
    check(read(OUTPUT / "story_scaffold.json") == scaffold, "stale scaffold")
    routes = index(scaffold["recovery"]["routes"])
    questions = index(read(P / "08_questions/question_register.json"))
    receipt = read(P / "04_graph/result_r24.json")
    check(not any(receipt["structural"].values()), "graph structural error")
    check({q["id"] for q in receipt["registered_questions"] if q["hil_in_focused_arc"]} == routes.keys(),
          "question outside graph focus")
    packets, summary = draft_inputs(scaffold)
    inputs = [i for d in packets.values() for i in d["evidence"]["intakes"] if i["intake_kind"] == "field_note"]
    check(len(inputs) == len(spec["field_notes"]) and {i["id"]: i["question_id"] for i in inputs} ==
          {k: v["target"] for k, v in spec["field_notes"].items()}, "missing or duplicated field input")
    check(all(i["text"].strip() and i["evidence_role"] == "research_trigger_not_evidence" for i in inputs),
          "field material without attribution boundary")
    claims = index([c for d in packets.values() for c in d["claims"]])
    fragments = index(read(P / "05_sources" / spec["corpus"]["evidence"])["fragments"])
    sources = {s["id"]: s for d in packets.values() for s in d["sources"]}
    check({f["id"] for d in packets.values() for f in d["fragments"]} == fragments.keys(),
          "fragment outside all packets")
    montage = read(OUT / "montage.json")
    choice = montage["placements"]
    check(choice.keys() == routes.keys(), "unplaced question")
    parts = {f.stem: read(f) for f in sorted((OUT / "parties").glob("*.json"))}
    check(list(parts) == list("ABCDE") and parts.keys() == montage["figures"].keys(), "part missing")
    sections = index([s for x in parts.values() for s in x["chapters"]])
    witnesses = read(P / "00_method/review_r25.json")
    check(witnesses.keys() == routes.keys(), "missing or extra reviewed return")
    paragraphs = {f"{sid}-{i:02}": para for sid, s in sections.items()
                  for i, para in enumerate(s["paragraphs"], 1)}
    for key, place in choice.items():
        witness = witnesses[key]
        for role in ("home", "return"):
            check(witness[role]["id"].split("-")[0] == place[role], "displaced " + role + " " + key)
        check_review(routes[key], place, witness, paragraphs, spec["retrieval"][key])
        validate_home(routes[key], place, sections, spec["retrieval"][key])
    used = defaultdict(list)
    joins = defaultdict(set)
    for path in sorted((P / "06_bridges").glob("*.json")):
        b = read(path)
        for key in ["from_claim", "to_claim"]:
            joins[b[key]].add(b["id"])

    title = ["# Porto, la part du passage", "*Du bâton de Rio de Onor aux quais du Douro*",
             "[Pièces et renvois](notes.md) · [Retour d’expérience](README.md)"]
    body, tagged = [], []
    notes = ["# Revenir aux pièces", "[Lire le récit](recit.md) · [Matrice des passages](matrice.csv) · "
             "[Corpus avec extraits et empreintes](../../05_sources/evidence_r24.json)",
             "Les numéros de paragraphe repartent à 1 dans chaque section. Chaque entrée identifie une proposition délimitée. "
             "Les notices de terrain décrivent les photographies privées. Les lectures anciennes reprennent la portée inscrite au registre. "
             "Les compléments de contexte sont des reformulations de travail. Un lien indexé peut ne donner accès qu’à un extrait."]
    audit = ["# Du carnet au chapitre", "Chaque ligne distingue le passage retenu de son contrepoint. Les liens relient des questions de lecture. Une ressemblance ne suffit pas à démontrer une filiation."]
    table = io.StringIO(newline="")
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["passage", "section", "question", "pilier_question", "pilier_piece", "source", "url",
                     "repere", "fragment", "assertion", "ponts_incidents", "apport", "limite", "rappel", "commentaire"])
    referred = set()
    hils = set()
    ids = set()
    detours = []
    chapters = 0
    for letter, x in parts.items():
        packet = packets[x["arc"]]
        local = {f["id"] for f in packet["fragments"]}
        qs = index(packet["evidence"]["recovery"])
        check(qs.keys() == {q for q, v in routes.items() if v["act"] == letter}, "lost question")
        heading = letter + " · " + x["title"]
        title.append("**[" + heading + "](#acte-" + letter + ")**\n\n" + " · ".join(
            "[" + s["title"] + "](#" + s["id"] + ")" for s in x["chapters"]))
        body.extend([f'<a id="acte-{letter}"></a>\n\n## {heading}', "*" + x["question"] + "*"])
        audit.extend(["## " + heading, x["gap"], x["strategy"], x["review"]])
        recap = read(OUTPUT / "arc_recaps" / (x["recap"] + ".json"))
        check(recap["arc"] == x["arc"], "wrong recap")
        audit.extend([recap["what_changed"][0], "Relance · " + recap["prepares_next"][0]["bullet"]])
        for q in sorted(qs):
            obj, place = questions[q], choice[q]
            files = " · ".join("[" + z + "](../../08_questions/" + z + ")" for z in qs[q]["inputs"])
            audit.extend(["### " + q + " · " + obj["question"], obj["hil"] + " · " + qs[q]["mechanism"],
                          files, "Test · " + obj["discriminating_test"], "Objection · " + obj["falsifier"],
                          "[Insertion " + place["home"] + "](recit.md#" + place["home"] + ") ↔ [Rappel "
                          + place["return"] + "](recit.md#" + place["return"] + ") · " + place["reading"]])
        for n, s in enumerate(x["chapters"]):
            key = s["id"]
            check(s["paragraphs"] and key == letter + str(n + 1), "empty or displaced section")
            if s["kind"] == "detour":
                label = "Détour"
                story = read(OUTPUT / "side_stories" / (s["side_story"] + ".json"))
                detours.append(story["id"])
                check(story["content"]["body_markdown"] == "\n\n".join(p["text"] for p in s["paragraphs"]),
                      "stale side story")
                check(0 < n < len(x["chapters"]) - 1 and
                      x["chapters"][n - 1]["title"] == story["placement"]["section_anchor"],
                      "lost host " + key)
                check(story["placement"]["return_to"].startswith("anchor:") and
                      story["placement"]["return_to"][7:].strip() and x["chapters"][n + 1]["paragraphs"][0]["text"].startswith(
                    story["placement"]["return_to"].removeprefix("anchor:")), "lost return")
                check(set(story["lineage"]["claim_ids"]) == {fragments[f]["claim_id"] for p in s["paragraphs"] for f in p["refs"]}, "story lineage")
            else:
                chapters += 1
                label = str(chapters)
            body.append(f'<a id="{key}"></a>\n\n### {label} · {s["title"]}')
            notes.append(f'<a id="{key}"></a>\n\n## [{key} · {s["title"]}](recit.md#{key})')
            audit.append("**" + key + " · " + s["title"] + "** — " + s["bridge"])
            for i, para in enumerate(s["paragraphs"], 1):
                pid = key + "-" + str(i).zfill(2)
                text, refs = para["text"], para["refs"]
                check(text.strip() and text not in ids, "empty or repeated paragraph")
                ids.add(text)
                check(refs and set(refs) <= local and len(set(refs)) == len(refs), "unbound passage " + pid)
                check(not set(refs) & spec["exceptions"].keys(), "weak witness " + pid)
                body.append(f'<a id="{pid}"></a>\n\n{text}')
                tags = []
                pointers = []
                for f in refs:
                    row = fragments[f]
                    src, cid = row["source_id"], row["claim_id"]
                    source = sources[src]
                    hil = claims[cid]["hil"]
                    hils.add(hil)
                    referred.add(cid)
                    used[f].append(pid)
                    tags.append("[claim:" + cid + "]")
                    pointers.append("[" + f + "](#" + f + ")")
                    candidates = [q for q in qs if f in spec["retrieval"][q]]
                    check(candidates, "outside retrieval " + pid + " " + f)
                    for q in sorted(candidates):
                        writer.writerow([pid, s["title"], q, qs[q]["hil"], hil, src, source.get("url"),
                                         row["locator"], f, cid, " ".join(sorted(joins[cid])), row["scope"],
                                         source["limitations"], choice[q]["return"], choice[q]["reading"]])
                tagged.append(text + " " + " ".join(tags))
                notes.append(f"[§ {i}](recit.md#{pid}) · " + " · ".join(pointers))
            body.append(f"[Pièces du passage](notes.md#{key})")
        fig = montage["figures"][letter]
        body.append("**" + fig["title"] + "**\n\n```mermaid\n" + fig["chart"] + "\n```")
    reserve = {**montage["reserve"], **spec["exceptions"]}
    check(fragments.keys() - used.keys() == reserve.keys(), "review unused or reactivated items")
    check(set(routes) == {r["id"] for d in packets.values() for r in d["questions"]},
          "question mismatch")
    check(hils == {f"HIL-{i:02}" for i in range(1,9)}, "missing pillar")
    notes.append("## Registre commenté")
    for f, row in sorted(fragments.items()):
        cid, sid = row["claim_id"], row["source_id"]
        source = sources[sid]
        url = source.get("url") or ""
        link = source["title"].replace("[", "(").replace("]", ")")
        if url.startswith(("https://", "http://")):
            link = "[" + link + "](<" + url + ">)"
        else:
            link += " · " + url
        notes.extend([f'<a id="{f}"></a>\n\n### {f} · {sid} · {cid} · {claims[cid]["hil"]}',
                      link + " · " + str(row["locator"]), row["scope"]])
        if "field_key" in row:
            check(len(row.get("context", "").split()) >= 30 and row["interpretive_limit"].strip(),
                  "missing contextual reading " + f)
            notes.append(row["context"])
        notes.append("**Limite** · " + source["limitations"])
        notes.append(" · ".join(f"[{pid}](recit.md#{pid})" for pid in used[f])
                     if f in used else "Réserve · " + reserve[f])
    report = {"dispositions": {cid: {"status": "not_selected_for_reader", "rationale":
               "Aucun fragment associé dans le corpus choisi."} for cid in claims if cid not in referred}}
    for f, why in reserve.items():
        cid = fragments[f]["claim_id"]
        if cid not in referred:
            report["dispositions"][cid]["rationale"] = why
    for f, citations in used.items():
        hosts = {sections[pid.split("-")[0]].get("side_story") for pid in citations}
        if len(hosts) == 1 and None not in hosts:
            report["dispositions"][fragments[f]["claim_id"]] = {
                "status": "included_as_side_story", "side_story_id": next(iter(hosts)),
                "paragraph_ids": citations, "rationale": "Contribution propre au détour."}
    coverage = coverage_completeness(P, "\n\n".join(tagged), report)
    check(not coverage["errors"], repr(coverage["errors"][:2]))
    check({c for c, v in coverage["claim_manifest"].items() if v["paragraph_count"]} == referred, "lost claim tags")
    packs = read(OUT / "lectures.json")
    thin = set(coverage["thin_claim_coverage_signal"])
    pending = {fid for fid in used if fragments[fid]["claim_id"] in thin}
    detail = ["# Les passages très chargés", "Le contrôle signale toute assertion à laquelle le partage égal des mots de son paragraphe attribue moins de 25 mots au total. Ces lectures portent sur les groupes de pièces que le texte rapproche. Elles ne changent ni la mesure ni le niveau de preuve."]
    for pid, row in packs.items():
        group = [fid for fid in sorted(pending) if pid in used[fid]]
        check(group and len(row["comment"].split()) >= 30, "empty critical reading " + pid)
        pending.difference_update(group)
        detail.extend(["## [" + pid + "](recit.md#" + pid + ") · " + row["title"], row["comment"],
                       " · ".join(f"[{fid}](notes.md#{fid})" for fid in group)])
    check(not pending, "unexamined thin evidence " + repr(pending))
    notes.insert(2, "[Lecture critique des passages très chargés](lectures.md)")
    metrics = dict(parts=len(parts), chapters=chapters, detours=len(detours), paragraphs=len(ids),
                   words=sum(len(t.split()) for t in ids), pillars=len(hils), cited=len(used),
                   claims=len(referred), available=len(fragments), held_out=len(reserve),
                   thin=len(coverage["thin_claim_coverage_signal"]), questions=len(routes))
    files = {"lectures.md": "\n\n".join(detail) + "\n", "recit.md": "\n\n".join(title + body) + "\n", "notes.md": "\n\n".join(notes) + "\n",
             "revue.md": "\n\n".join(audit) + "\n", "matrice.csv": table.getvalue(),
             "couverture.json": encode(coverage)}
    inputs = [P / "00_method/reprise.json", P / "04_graph/result_r24.json", OUTPUT / "story_scaffold.json",
              OUT / "montage.json", OUT / "lectures.json", *sorted((OUT / "parties").glob("*.json"))]
    files["edition.json"] = encode(dict(candidate=spec["edition"], promotion="hold", metrics=metrics,
        side_stories=detours, packets=summary, occurrences=used, reserve=reserve,
        inputs={p.relative_to(P).as_posix(): sha(p) for p in inputs},
        outputs={k: hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()}))
    return files, metrics


def run(write=False):
    files, metrics = compose()
    pin = read(P / "00_method/edition_r25.json")
    canonical = P / read(P / "00_method/output_state.json")["canonical_markdown"]
    check_edition(P, OUT, pin, files, canonical)
    for name, value in files.items():
        path = OUT / name
        if write:
            path.write_bytes(value.encode())
        check(path.read_bytes() == value.encode(), "stale candidate file: " + name)
    return metrics


if __name__ == "__main__":
    print(run(sys.argv[1:] == ["--write"]))
