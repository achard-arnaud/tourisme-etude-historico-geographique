#!/usr/bin/env python3
"""Record or verify one deterministic reader URL audit in an external store."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys

from audit_reader_lineage import audit, normalize
from voyage_identity import Once, checked_path, read_json, resolve

ENGINE = Path(__file__).resolve().parents[1]
MODULES = ("lineage_run.py", "voyage_identity.py", "audit_reader_lineage.py")


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    path = checked_path(path)
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f"expected regular file: {path}")
    return path.read_bytes()


def engine_pin():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ENGINE)

    sha = git("rev-parse", "--verify", "HEAD").decode().strip()
    modules = {}
    for name in MODULES:
        path = f"scripts/{name}"
        data = read(ENGINE / path)
        if data != git("show", f"{sha}:{path}"):
            raise ValueError(f"engine differs from commit: {path}")
        modules[path] = digest(data)
    return {"sha": sha, "modules": modules, "python": platform.python_version(),
            "implementation": sys.implementation.name, "platform": sys.platform,
            "dependencies": "Python standard library"}


def combine_sources(local, shared):
    sources, ids, urls = [], set(), set()
    for data, is_shared in ((local, False), (shared, True)):
        rows = read_json(data)
        if not isinstance(rows, list):
            raise ValueError("expected an array of sources")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
                raise ValueError("missing source identity")
            claims = row.get("claims_supported", [])
            if not isinstance(claims, list) or not all(isinstance(s, str) for s in claims):
                raise ValueError("invalid claim references")
            if is_shared and claims:
                raise ValueError("claim references belong to a local register")
            url = row.get("url", "")
            if not isinstance(url, str):
                raise ValueError("invalid source URL")
            key = normalize(url)
            if row["id"] in ids or (key and key in urls):
                raise ValueError("ambiguous source identity or URL")
            ids.add(row["id"])
            urls.add(key)
            sources.append(row)
    return sources


def prepare(project, store, case_id, run_id):
    inputs = {}

    def load(root, name):
        data = read(root / name)
        inputs[name] = digest(data)
        return data

    metadata = read_json(load(project, "project.json"))
    if not isinstance(metadata, dict) or metadata.get("case_id") != case_id:
        raise ValueError("case changed during selection")
    config = read_json(load(project, "00_method/output_state.json"))
    if not isinstance(config, dict) or config.get("schema_version") != 1:
        raise ValueError("unsupported output state")
    reader = config.get("canonical_markdown")
    if (not isinstance(reader, str) or not reader.startswith("09_output/")
            or "\\" in reader or Path(reader).suffix != ".md" or Path(reader).as_posix() != reader):
        raise ValueError("expected a canonical Markdown file in 09_output")
    body = load(project, reader)
    sources = combine_sources(load(project, "05_sources/source_register.json"),
                              load(store, "shared/source_register.json"))
    context = {"schema_version": 1, "case_id": case_id, "run_id": run_id,
               "engine": engine_pin(), "inputs": inputs,
               "operation": "candidate_reader_lineage", "reader": reader}
    return context, encode(audit(body.decode("utf-8"), sources))


def require_exact(path, expected):
    if read(path) != expected:
        raise ValueError(f"verification failed for {path.name}")


def execute(mode, inventory, store, case_id, run_id, attempt_id):
    for identifier in (run_id, attempt_id):
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", identifier):
            raise ValueError("expected a simple lowercase run or attempt id")
    inventory, store = checked_path(inventory), checked_path(store)
    if (store.is_relative_to(inventory) or inventory.is_relative_to(store)
            or store.is_relative_to(ENGINE) or ENGINE.is_relative_to(store)):
        raise ValueError("keep the store separate from the inventory and the engine")
    match = resolve(inventory, case_id=case_id)
    if match["status"] != "resume":
        raise ValueError(f'case resolution failed: {match["status"]}')
    run = checked_path(store / "runs" / case_id / run_id)
    attempt = checked_path(run / attempt_id)
    pin = run / "inputs.json"
    receipt = attempt / "receipt.json"
    output = attempt / "exports/lineage.json"
    context, payload = prepare(Path(match["project"]), store, case_id, run_id)
    record = encode({**context, "attempt_id": attempt_id, "output": "exports/lineage.json",
                     "output_sha256": digest(payload)})

    if mode == "verify" or run.exists():
        require_exact(pin, encode(context))
    else:
        run.mkdir(parents=True, exist_ok=False)
        with pin.open("xb") as handle:
            handle.write(encode(context))
    if mode == "verify":
        require_exact(receipt, record)
        require_exact(output, payload)
    else:
        # Never repair or reuse a partial attempt. Publish its receipt last.
        attempt.mkdir(exist_ok=False)
        output.parent.mkdir()
        with output.open("xb") as handle:
            handle.write(payload)
        with receipt.open("xb") as handle:
            handle.write(record)
    return {"mode": mode, "receipt": str(receipt), "output_sha256": digest(payload)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("record", "verify"))
    parser.add_argument("--inventory", type=Path, required=True, action=Once)
    parser.add_argument("--store", type=Path, required=True, action=Once)
    for name in ("case", "run", "attempt"):
        parser.add_argument(f"--{name}-id", required=True, action=Once)
    try:
        print(json.dumps(execute(**vars(parser.parse_args()))))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
