"""Verify reviewed narrative passages independently of an edition's renderer."""
import hashlib
import json


def review_digest(route, placement, witness, paragraphs):
    """Fingerprint a *reviewed* pair. Neither a word match nor this digest judges meaning."""
    pair = []
    for role in ("home", "return"):
        point = witness[role]
        paragraph = paragraphs.get(point["id"])
        if not paragraph or not paragraph["text"].strip() or point["fragment"] not in paragraph["refs"]:
            raise ValueError(f"{route['id']}: missing {role} evidence at {point['id']}")
        pair.append((point, paragraph))
    if witness["home"]["id"] == witness["return"]["id"]:
        raise ValueError(f"{route['id']}: circular return")
    payload = json.dumps([route, placement, pair], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def check_review(route, placement, witness, paragraphs, selected):
    if witness["home"]["fragment"] not in selected:
        raise ValueError(f"{route['id']}: unselected evidence at home")
    if review_digest(route, placement, witness, paragraphs) != witness["sha256"]:
        raise ValueError(f"{route['id']}: stale passage review")


def check_edition(project, directory, pin, files, canonical, *, verify_only=False):
    """Check a reassembly against an external review before touching any file.

    files is a mapping of filenames to the rebuilt Unicode payloads, including
    edition.json. It must not be possible to approve a different text merely
    by regenerating the manifest beside it.
    """
    if directory.resolve() != project.resolve() / pin["directory"]:
        raise ValueError("unreviewed edition directory")
    if not directory.resolve().is_relative_to(project.resolve()):
        raise ValueError("edition outside project")
    manifest = json.loads(files["edition.json"])
    if manifest["candidate"] != pin["candidate"] or directory.name != pin["candidate"]:
        raise ValueError("wrong edition identity")
    outputs = manifest["outputs"]
    if set(files) != set(outputs) | {"edition.json"} or "edition.json" in outputs:
        raise ValueError("unexpected edition files")
    if outputs.get(pin["manuscript"]) != pin["sha256"]:
        raise ValueError("unreviewed manuscript")
    for name, digest in {**outputs, "edition.json": pin["manifest_sha256"]}.items():
        target = directory / name
        if (target.parent != directory or target.is_symlink()
                or (target.resolve() == canonical.resolve() and not verify_only)
                or (target.exists() and target.stat().st_nlink > 1)):
            raise ValueError("unsafe edition output")
        if hashlib.sha256(files[name].encode()).hexdigest() != digest:
            raise ValueError("changed edition file " + name)
