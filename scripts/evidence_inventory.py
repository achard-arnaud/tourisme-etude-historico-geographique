"""Read and fingerprint one project's source and claim records, including v3 overrides."""
from lineage_run import digest, encode, read
from voyage_identity import checked_path, read_case, read_json


def required(row, field):
    value = row.get(field) if isinstance(row, dict) else None
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"expected a non-empty {field}")
    return value


def rows(value, field):
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError(f"expected a list of records: {field}")
    return value


def ids(row, field):
    values = row.get(field, [])
    if (not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values)
            or len(values) != len(set(values))):
        raise ValueError(f"invalid or repeated IDs: {field}")
    return values


def index(records, key, label):
    result = {}
    for item in rows(records, label):
        identity = key(item)
        if identity in result:
            raise ValueError(f"duplicate {label}: {identity}")
        result[identity] = item
    return result


def files(directory, pattern):
    # Path.glob can suppress a permission error. Never report a partial inventory.
    return sorted(p for p in checked_path(directory).iterdir() if p.match(pattern))


class Inventory:
    def __init__(self, project):
        self.root = checked_path(project)
        self.inputs = {}
        self.case_id = read_case(self.root)["case_id"]
        self.load(self.root / "project.json")
        self.sources, self.claims, self.registers = {}, {}, {}
        for path in files(self.root / "05_sources", "source_register*.json"):
            for row in rows(self.load(path), path.name):
                sid = required(row, "id")
                if sid in self.sources:
                    raise ValueError(f"duplicate source: {sid}")
                self.sources[sid] = row
                self.registers[sid] = path.name
        for arc in files(self.root / "01_arcs", "*"):
            folder = checked_path(arc / "claims")
            if not folder.exists():
                continue
            for path in files(folder, "*.json"):
                row = self.load(path)
                cid = required(row, "id")
                if cid in self.claims:
                    raise ValueError(f"duplicate claim: {cid}")
                self.claims[cid] = row
        overrides = checked_path(self.root / "00_method/v3_contract_overrides.json")
        patches = self.load(overrides) if overrides.exists() else {}
        if not isinstance(patches, dict):
            raise ValueError("invalid v3 overrides")
        self.raw_tiers = {sid: s.get("tier") for sid, s in self.sources.items()}
        self.raw_roles = {sid: s.get("anchor_role") for sid, s in self.sources.items()}
        for name, records in (("sources", self.sources), ("claims", self.claims)):
            section = patches.get(name, {})
            if not isinstance(section, dict):
                raise ValueError(f"invalid {name} overrides")
            for key, patch in section.items():
                if key not in records or not isinstance(patch, dict) or patch.get("id", key) != key:
                    raise ValueError(f"invalid override: {key}")
                records[key] = {**records[key], **patch}

    def load(self, path):
        data = read(path)
        self.inputs[path.relative_to(self.root).as_posix()] = digest(data)
        return read_json(data)

    @property
    def fingerprint(self):
        return digest(encode(self.inputs))
