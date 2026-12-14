#!/usr/bin/env python3
"""Select one workflow manifest and audit its recorded routing and evidence paths."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

ALLOWED_EXECUTION_STATUS = {"executed", "verified"}
DEBUG = bool(os.environ.get("SKILL_DEBUG"))


def _project_root(repo, value):
    if not isinstance(value, (str, Path)):
        raise ValueError(f"invalid project root: {value!r}")
    path = Path(value)
    if not path.parts or path.is_absolute() or ".." in path.parts or "\\" in str(value):
        raise ValueError(f"expected a repository-relative project root: {value!r}")
    if (repo / path).resolve() != repo / path:
        raise ValueError(f"linked project root: {value!r}")
    return path.as_posix()


def _read_manifest(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return data


def _run_id(path, data):
    value = data.get("run_id")
    if not isinstance(value, str) or value != value.strip() or value in ("", "run-id"):
        raise ValueError(f"{path.name}: missing, ambiguous or placeholder run_id")
    return value


def _select(repo, project=None, *, structural=False):
    repo = repo.resolve()
    target = _project_root(repo, project) if project is not None else None
    projects = set()
    candidates = []
    ids = {}
    for path in sorted((repo / "docs").glob("RUN*_MANIFEST.json")):
        match = re.match(r"RUN(\d+)", path.name)
        if not match:
            continue
        if path.resolve() != path:
            raise ValueError(f"linked manifest: {path.name}")
        data = _read_manifest(path)
        roots = data.get("project_roots", [])
        if not isinstance(roots, list):
            raise ValueError(f"{path.name}: expected a project_roots array")
        scope = {_project_root(repo, root) for root in roots}
        if len(scope) != len(roots):
            raise ValueError(f"{path.name}: duplicate project_roots")
        projects.update(scope)
        # Older archives can lack a scope. They must never stand in for a trip.
        if scope and isinstance(data.get("run_id"), str):
            ids.setdefault(data["run_id"].strip(), []).append(path.name)
        if target is not None and target not in scope:
            continue
        if structural or data.get("status") == "reviewed":
            candidates.append((int(match.group(1)), path, data, scope))

    if not candidates:
        kind = "numbered" if structural else "reviewed"
        raise FileNotFoundError(f"no {kind} workflow manifest for {target or 'this repository'}")
    highest = max(row[0] for row in candidates)
    winners = [row for row in candidates if row[0] == highest]
    if len(winners) != 1:
        names = ", ".join(row[1].name for row in winners)
        raise ValueError(f"ambiguous RUN{highest}: {names}. Specify a manifest path or --project")
    _, path, data, scope = winners[0]
    if not scope:
        raise ValueError(f"{path.name}: missing project_roots. Specify a manifest path")
    if target is None and scope != projects:
        raise ValueError("ambiguous projects: specify --project or a manifest path")
    run_id = _run_id(path, data)
    if len(ids[run_id]) > 1:
        raise ValueError(f"ambiguous run_id {run_id!r}: {ids[run_id]}")
    for root in scope:
        if not (repo / root).is_dir():
            raise FileNotFoundError(f"{path.name}: missing project directory {root}")
    return path, data


def latest_manifest(repo: Path, project=None) -> Path:
    """Return the unique latest reviewed manifest in the requested scope."""
    return _select(repo, project)[0]


def main():
    repo = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("manifest", nargs="?", help="explicit path for a structural audit")
    selection.add_argument("--latest", action="store_true", help="latest reviewed run (default)")
    selection.add_argument("--latest-structural", action="store_true",
                           help="audit the latest recorded run regardless of review status")
    parser.add_argument("--project", action="append", help="one exact repository-relative root")
    args = parser.parse_args()
    if args.project and (args.manifest is not None or len(args.project) != 1):
        parser.error("use one --project with automatic selection only")
    project = args.project[0] if args.project else None
    try:
        if args.manifest is not None:
            path = repo / args.manifest
            data = _read_manifest(path)
            _run_id(path, data)
        else:
            path, data = _select(repo, project, structural=args.latest_structural)
    except (OSError, ValueError, RuntimeError) as exc:
        if DEBUG:
            raise
        print(f"ERROR: invalid workflow manifest: {exc}", file=sys.stderr)
        return 1
    errors=[];known={p.parent.name for p in (repo/'skills').glob('*/SKILL.md')};dispatched=data.get('dispatched_skills') or [];skipped=data.get('skipped_skills') or [];seen=set()
    for entry in dispatched:
        name=entry.get('skill')
        if name not in known:errors.append(f'unknown dispatched skill: {name}')
        if name in seen:errors.append(f'duplicate skill routing: {name}')
        seen.add(name)
        if entry.get('status') not in ALLOWED_EXECUTION_STATUS:errors.append(f'invalid execution status for {name}')
        if not entry.get('reason'):errors.append(f'missing dispatch reason for {name}')
        outputs=entry.get('outputs') or []
        if not outputs:errors.append(f'missing output evidence for {name}')
        for rel in outputs:
            if not (repo/rel).exists():errors.append(f'missing workflow evidence path for {name}: {rel}')
    for entry in skipped:
        name=entry.get('skill')
        if name not in known:errors.append(f'unknown skipped skill: {name}')
        if name in seen:errors.append(f'duplicate skill routing: {name}')
        seen.add(name)
        if not entry.get('reason'):errors.append(f'missing skip reason for {name}')
    if data.get('status')=='reviewed' and seen!=known:
        if known-seen:errors.append('unrouted skills: '+', '.join(sorted(known-seen)))
        if seen-known:errors.append('unrecognized routed skills: '+', '.join(sorted(seen-known)))
    for key in ('run_id','mode','state_before','state_after','promotion_decision'):
        if not data.get(key):errors.append(f'missing manifest field: {key}')
    for e in errors:print('ERROR:',e,file=sys.stderr)
    if errors:return 1
    audit = "structural" if args.latest_structural or args.manifest else "latest reviewed"
    print(f"WORKFLOW AUDIT OK: {path.name}, {len(dispatched)} dispatched, "
          f"{len(skipped)} skipped, {len(known)} known skills. "
          f"Audit={audit}, run_id={data['run_id']}, status={data.get('status', 'unspecified')}, "
          f"project_roots={data.get('project_roots', [])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
