#!/usr/bin/env python3
"""Rehearse a directory archive and its restoration. No deletion operation."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat

from lineage_run import combine_sources
from voyage_identity import Once, checked_path, read_json, resolve


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()


def regular(path):
    info = checked_path(path).lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"expected a private regular file: {path}")
    return path


def collect(path, name, entries):
    checked_path(path)
    if path.name == ".git" or "\\" in path.name:
        raise ValueError(f"unsupported archive entry: {path.name}")
    info = path.lstat()
    if stat.S_ISDIR(info.st_mode):
        entries[name] = None
        for child in sorted(path.iterdir()):
            collect(child, f"{name}/{child.name}", entries)
    else:
        entries[name] = regular(path)


def live(inventory, store, case_id):
    selected = resolve(inventory, case_id=case_id)
    if selected["status"] != "resume":
        raise ValueError("case is absent or ambiguous")
    case = Path(selected["project"])
    if {p.name for p in store.iterdir()} != {"runs", "shared"}:
        raise ValueError("expected only runs and shared in the store")
    shared = checked_path(store / "shared")
    if {p.name for p in shared.iterdir()} != {"source_register.json"}:
        raise ValueError("unexpected shared dependencies")
    runs = checked_path(store / "runs" / case_id)
    if not runs.is_dir():
        raise ValueError("missing run directory for case")
    entries = dict.fromkeys(("cases", "store", "store/runs", "store/shared"))
    collect(case, f"cases/{case.name}", entries)
    collect(runs, f"store/runs/{case_id}", entries)
    register = regular(shared / "source_register.json")
    combine_sources(b"[]", register.read_bytes())
    entries["store/shared/source_register.json"] = register
    for name, path in entries.items():
        if path is None:
            continue
        if path.name == "project.json" and path != case / "project.json":
            raise ValueError("nested case in selected data")
        if name.startswith("store/runs/") and path.name in {"inputs.json", "receipt.json"}:
            data = read_json(path.read_bytes())
            if not isinstance(data, dict) or data.get("case_id") != case_id:
                raise ValueError("run metadata belongs to a different case")
    return entries


def payload(directory):
    data = checked_path(directory / "data")
    entries = {}
    for child in sorted(data.iterdir()):
        collect(child, child.name, entries)
    return entries


def manifest(entries, case_id):
    items = {}
    for name, path in entries.items():
        if path is None:
            items[name] = None
        else:
            with regular(path).open("rb") as stream:
                items[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return encode({"schema_version": 1, "case_id": case_id, "entries": items})


def check(data, expected):
    if data != expected:
        raise ValueError("inventory or contents changed")


def copy_new(entries, destination):
    destination.mkdir(mode=0o700, exist_ok=False)
    root = destination / "data"
    root.mkdir()
    # Names come from the directory walk, never from untrusted manifest keys.
    for name, source in sorted(entries.items()):
        target = root / name
        if source is None:
            target.mkdir()
        else:
            with regular(source).open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)


def publish(path, data):
    with path.open("xb") as handle:
        handle.write(data)


def read_archive(archive, sha256):
    if {p.name for p in archive.iterdir()} != {"manifest.json", "data"}:
        raise ValueError("incomplete or unexpected archive contents")
    original = regular(archive / "manifest.json").read_bytes()
    check(hashlib.sha256(original).hexdigest(), sha256)
    return original


def boundaries(roots):
    for index, root in enumerate(roots):
        for other in roots[:index]:
            if root.is_relative_to(other) or other.is_relative_to(root):
                raise ValueError("inventory, store, archive and restore must be disjoint")
    for target in roots[2:]:
        if any((p / ".git/HEAD").exists() or (p / ".git").is_file()
               or (p / "project.json").exists() for p in target.parents):
            raise ValueError("keep archive and restoration outside repositories and live cases")


def execute(mode, inventory, store, case_id, archive, restored=None, sha256=None):
    roots = [checked_path(p) for p in (inventory, store, archive)]
    inventory, store, archive = roots
    if mode != "pack":
        restored = checked_path(restored)
        roots.append(restored)
    boundaries(roots)
    if mode == "pack":
        entries = live(inventory, store, case_id)
        original = manifest(entries, case_id)
        copy_new(entries, archive)
        check(manifest(payload(archive), case_id), original)
        check(manifest(live(inventory, store, case_id), case_id), original)
        publish(archive / "manifest.json", original)
        return {"status": "packed", "case_id": case_id,
                "sha256": hashlib.sha256(original).hexdigest()}

    original = read_archive(archive, sha256)
    archived = payload(archive)
    check(manifest(archived, case_id), original)
    scoped = live(archive / "data/cases", archive / "data/store", case_id)
    check(manifest(scoped, case_id), original)
    proof = {"status": "restored", "schema_version": 1, "case_id": case_id, "sha256": sha256}
    receipt = restored / "restoration.json"
    if mode == "restore":
        copy_new(archived, restored)
        check(manifest(payload(restored), case_id), original)
        check(manifest(payload(archive), case_id), original)
        check(read_archive(archive, sha256), original)
        publish(receipt, encode(proof))
        return proof

    if {p.name for p in restored.iterdir()} != {"restoration.json", "data"}:
        raise ValueError("incomplete or unexpected restoration contents")
    check(regular(receipt).read_bytes(), encode(proof))
    check(manifest(payload(restored), case_id), original)
    check(manifest(live(inventory, store, case_id), case_id), original)
    files = {}
    for name, value in read_json(original)["entries"].items():
        if value is not None:
            reason = "shared dependency" if name.startswith("store/shared/") else "no removal authorised"
            files[name] = {"sha256": value, "action": "KEEP", "reason": reason}
    return {"status": "verified", "schema_version": 1, "case_id": case_id, "sha256": sha256,
            "files": files, "delete": [], "purge": "BLOCKED",
            "limits": ["other cases and engine builds kept", "Git history not inventoried",
                       "external backups not inventoried", "no exclusive lock or deletion authority"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name in ("pack", "restore", "plan"):
        command = modes.add_parser(name, allow_abbrev=False)
        for option in ("inventory", "store", "archive"):
            command.add_argument(f"--{option}", type=Path, action=Once, required=True)
        command.add_argument("--case-id", action=Once, required=True)
        if name != "pack":
            command.add_argument("--restored", type=Path, action=Once, required=True)
            command.add_argument("--sha256", action=Once, required=True)
    try:
        result = execute(**vars(parser.parse_args()))
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc), "delete": []}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
