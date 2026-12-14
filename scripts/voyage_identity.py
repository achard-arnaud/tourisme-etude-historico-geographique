#!/usr/bin/env python3
"""Read a dedicated directory of sibling projects. Never create or update a case."""
import argparse
from datetime import date
import json
from pathlib import Path
import stat
import unicodedata
from uuid import UUID


class Once(argparse.Action):
    """Do not let argparse silently replace an earlier identity or output."""

    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"repeated option: {option_string}")
        setattr(namespace, self.dest, values)


def checked_path(path):
    """Check links before normalisation, including a dangling final component."""
    path = Path(path).absolute()
    if ".." in path.parts:
        raise ValueError(f"parent traversal not allowed: {path}")
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            raise ValueError(f"symlink not allowed: {part}")
    return path.resolve()


def _folder(value):
    if (not value or value.strip() != value or value in {".", ".."}
            or "/" in value or "\\" in value or Path(value).name != value):
        raise ValueError("expected one folder name")
    return value


def _case_id(value):
    parsed = UUID(value) if isinstance(value, str) else None
    if parsed is None or str(parsed) != value or parsed.version != 4:
        raise ValueError("expected a canonical UUID v4")
    return value


def _stay(values):
    if not isinstance(values, (tuple, list)) or len(values) != 2:
        raise ValueError("expected two stay dates")
    for value in values:
        if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
            raise ValueError("expected YYYY-MM-DD")
    if values[0] > values[1]:
        raise ValueError("stay starts after its end")
    return list(values)


def _label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a non-empty label")
    return unicodedata.normalize("NFC", value.strip())


def _unique_pairs(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate key in project.json")
    return record


def read_json(data):
    """Reject duplicate keys instead of silently choosing a value."""
    return json.loads(data, object_pairs_hook=_unique_pairs)


def read_case(project):
    project = checked_path(project)
    path = project / "project.json"
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"expected regular file: {path}")
    data = read_json(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("method") != "tourisme-etude-historico-geographique"
            or data.get("version") != 3):
        raise ValueError(f"unknown project format: {path}")
    row = {"project": str(project), "name": _label(data.get("name")),
           "case_id": None, "destination": None, "stay": None}
    if any(key in data for key in ("case_id", "destination", "stay")):
        row.update(case_id=_case_id(data.get("case_id")),
                   destination=_label(data.get("destination")), stay=_stay(data.get("stay")))
    return row


def inventory(root):
    cases = []
    for path in sorted(checked_path(root).iterdir()):
        if not stat.S_ISDIR(path.lstat().st_mode):
            raise ValueError(f"expected a project directory: {path}")
        cases.append(read_case(path))
    return cases


def resolve(root, *, case_id=None, destination=None, stay=None, folder=None, new=None):
    rows = inventory(root)
    if case_id is not None:
        key = _case_id(case_id)
        exact = [r for r in rows if r["case_id"] == key]
        if len(exact) > 1:
            return {"status": "ambiguous", "reason": "duplicate case_id", "candidates": exact}
        rows = exact
    if folder is not None:
        name = _folder(folder)
        rows = [r for r in rows if Path(r["project"]).name == name]
    if new is not None:
        target = checked_path(root) / _folder(new)
        if case_id is not None or folder is not None or target.exists():
            raise ValueError("new requires a free target and no existing identity")
    if destination is not None:
        key = _label(destination).casefold()
        rows = [r for r in rows if r["destination"] is None or r["destination"].casefold() == key]
    if stay is not None:
        start, end = _stay(stay)
        rows = [r for r in rows if r["stay"] is None
                or (r["stay"][0] <= end and r["stay"][1] >= start)]
    if not rows and new is not None and destination and stay:
        return {"status": "new", "project": str(target), "candidates": []}
    if len(rows) > 1:
        return {"status": "ambiguous", "reason": "multiple candidates", "candidates": rows}
    if rows and case_id:
        return {"status": "resume", "project": rows[0]["project"], "candidates": rows}
    return {"status": "needs_identity", "candidates": rows,
            "reason": "check the case_id or specify a new folder, destination and stay"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--inventory", required=True, type=Path, action=Once)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--case-id", action=Once)
    parser.add_argument("--folder", action=Once)
    parser.add_argument("--new", metavar="FOLDER", action=Once)
    parser.add_argument("--destination", action=Once)
    parser.add_argument("--stay", nargs=2, metavar=("START", "END"), action=Once)
    args = vars(parser.parse_args())
    root = args.pop("inventory")
    try:
        if args.pop("list"):
            if any(value is not None for value in args.values()):
                raise ValueError("--list does not take filters")
            result = {"status": "inventory", "candidates": inventory(root)}
        else:
            result = resolve(root, **args)
    except (ValueError, OSError) as exc:
        result = {"status": "blocked", "reason": str(exc)}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] in {"new", "resume", "inventory"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
