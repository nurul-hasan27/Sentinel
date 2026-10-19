"""blocks.py — find and validate block manifests (blocks/<plane>/<name>/block.yaml).
Plain English: the catalogue of Lego pieces. Every UI renders from these manifests,
so no UI code is needed for a new block. See docs/DEMO_SYSTEM.md section 2."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
PLANES = ["core", "signal", "trust", "shield", "lifecycle", "facility", "scale", "system", "observe"]
KINDS = ["device", "fault", "stimulus", "check", "system", "observe"]
STATUSES = ["built", "prototype", "planned"]

MANIFEST_SCHEMA = {
    "type": "object",
    "required": ["id", "version", "plane", "kind", "status", "features", "title_plain", "summary_plain",
                 "analogy", "summary_eng", "params", "requires", "provides", "nodes", "probes"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "string", "pattern": r"^[a-z0-9-]+/[a-z0-9-]+$"},
        "version": {"type": "integer", "minimum": 1},
        "plane": {"enum": PLANES}, "kind": {"enum": KINDS}, "status": {"enum": STATUSES},
        "features": {"type": "array", "items": {"type": "string"}},
        "title_plain": {"type": "string", "minLength": 1}, "summary_plain": {"type": "string", "minLength": 1},
        "analogy": {"type": "string"}, "summary_eng": {"type": "string", "minLength": 1},
        "params": {"type": "object"},
        "outputs": {"type": "array", "items": {"type": "string"}},
        "requires": {"type": "array", "items": {"type": "string"}},
        "provides": {"type": "array", "items": {"type": "string"}},
        "nodes": {"type": "array", "items": {"type": "string"}},
        "probes": {"type": "array", "items": {"type": "string"}},
        "expects": {"type": "array"}, "reuse": {"type": "array", "items": {"type": "string"}},
    },
}
_mv = Draft202012Validator(MANIFEST_SCHEMA)


@dataclass
class Manifest:
    data: dict
    path: Path

    @property
    def id(self) -> str: return self.data["id"]

    def params_schema(self) -> dict:
        """JSON Schema for this block's params, built from the manifest's compact form."""
        props = {}
        for name, spec in self.data["params"].items():
            props[name] = {k: v for k, v in spec.items() if k in ("type", "enum", "minimum", "maximum", "default")}
        return {"type": "object", "properties": props, "additionalProperties": False}

    def defaults(self) -> dict:
        return {n: s["default"] for n, s in self.data["params"].items() if "default" in s}


def load_manifest(path: Path) -> Manifest:
    data = yaml.safe_load(path.read_text())
    errs = [f"{'.'.join(map(str, e.path)) or 'manifest'}: {e.message}" for e in _mv.iter_errors(data)]
    if not errs:
        for n, s in data["params"].items():
            if "default" not in s:
                errs.append(f"params.{n}: default is required")
        if data["id"] != f"{path.parent.parent.name}/{path.parent.name}" and data["id"].split('/')[0] != data["plane"]:
            errs.append("id prefix must equal plane")
    if errs:
        raise ValueError(f"{path}: " + "; ".join(errs))
    return Manifest(data, path)


def load_all(root: Path | None = None) -> dict[str, Manifest]:
    base = (root or ROOT) / "blocks"
    found: dict[str, Manifest] = {}
    for p in sorted(base.glob("*/*/block.yaml")):
        m = load_manifest(p)
        if m.id in found:
            raise ValueError(f"duplicate block id {m.id}")
        found[m.id] = m
    return found
