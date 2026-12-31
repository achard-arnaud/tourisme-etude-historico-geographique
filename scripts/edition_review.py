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
