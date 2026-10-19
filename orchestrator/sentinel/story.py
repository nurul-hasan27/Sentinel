"""story.py — load, check and resolve story files (stories/<name>.yaml).
Plain English: reads a story and rejects impossible ones before anything runs
(unknown block, bad parameter, a step that needs something not yet provided).
See docs/DEMO_SYSTEM.md section 3."""
from __future__ import annotations
import re
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator
from .blocks import Manifest, load_all

STEP_KEYS = {"use", "with", "expect", "pause", "wait_until", "parallel", "timeout_s", "after_s"}
VAR = re.compile(r"\$\{([A-Za-z0-9_]+)\}")


class StoryError(ValueError):
    pass


def substitute(value, variables: dict):
    if isinstance(value, str):
        m = VAR.fullmatch(value)
        if m:
            if m.group(1) not in variables:
                raise StoryError(f"unknown variable ${{{m.group(1)}}}")
            return variables[m.group(1)]
        return VAR.sub(lambda mm: str(variables[mm.group(1)]) if mm.group(1) in variables else (_ for _ in ()).throw(StoryError(f"unknown variable ${{{mm.group(1)}}}")), value)
    if isinstance(value, dict):
        return {k: substitute(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute(v, variables) for v in value]
    return value


def load(path: Path | str, overrides: dict | None = None, catalogue: dict[str, Manifest] | None = None,
         initial_caps: set[str] | None = None) -> dict:
    """Return the resolved story dict. Raises StoryError naming the step and reason."""
    path = Path(path)
    story = yaml.safe_load(path.read_text())
    if not isinstance(story, dict):
        raise StoryError(f"{path}: story must be a mapping")
    for key in ("story", "title", "steps"):
        if key not in story:
            raise StoryError(f"{path}: missing '{key}'")
    cat = catalogue if catalogue is not None else load_all()
    variables = {**(story.get("vars") or {}), **(overrides or {})}
    unknown_set = set(overrides or {}) - set(story.get("vars") or {})
    if unknown_set:
        raise StoryError(f"--set names unknown variable(s): {sorted(unknown_set)}")
    caps = set(initial_caps or ())
    resolved_steps = []
    for i, raw in enumerate(story["steps"], 1):
        label = f"step {i}"
        extra = set(raw) - STEP_KEYS
        if extra:
            raise StoryError(f"{label}: unknown key(s) {sorted(extra)}")
        step = substitute(raw, variables)
        if "pause" in step:
            resolved_steps.append(step); continue
        if "wait_until" in step:
            w = step["wait_until"]
            if not isinstance(w, dict) or not (set(w) & {"contains"}) or set(w) - {"contains", "probe", "timeout_s"}:
                raise StoryError(f"{label}: wait_until needs 'contains' (text to wait for) and optionally 'probe' and 'timeout_s'")
            resolved_steps.append(step); continue
        if "parallel" in step:
            subs = step["parallel"]
            if not isinstance(subs, list) or not subs:
                raise StoryError(f"{label}: parallel needs a list of steps")
            snapshot = set(caps); resolved_subs = []
            for j, sub in enumerate(subs, 1):
                extra = set(sub) - {"use", "with", "expect", "after_s"}
                if extra:
                    raise StoryError(f"{label}.{j}: unknown key(s) {sorted(extra)}")
                resolved_subs.append(_check_use(sub, f"{label}.{j}", cat, snapshot, caps))
            step["parallel"] = resolved_subs
            resolved_steps.append(step); continue
        if "use" not in step:
            raise StoryError(f"{label}: needs 'use', 'pause', 'wait_until' or 'parallel'")
        step = _check_use(step, label, cat, caps, caps)

        resolved_steps.append(step)
    return {**story, "vars": variables, "steps": resolved_steps}


def _check_use(step: dict, label: str, cat: dict, caps_view: set, caps_out: set) -> dict:
    """Validate one block step; requires are checked against caps_view, provides are added to caps_out."""
    bid = step["use"]
    if bid not in cat:
        raise StoryError(f"{label}: unknown block '{bid}' (see `sentinel blocks`)")
    m = cat[bid]
    label = f"{label} ({bid})"
    if m.data["status"] == "planned":
        raise StoryError(f"{label}: block is 'planned' and cannot run yet")
    params = {**m.defaults(), **(step.get("with") or {})}
    for e in Draft202012Validator(m.params_schema()).iter_errors(params):
        where = ".".join(map(str, e.path)) or "with"
        raise StoryError(f"{label}: parameter {where}: {e.message}")
    missing = [c for c in m.data["requires"] if c not in caps_view]
    if missing:
        raise StoryError(f"{label}: needs {missing} first, but no earlier step provides it")
    caps_out.update(m.data["provides"])
    for ex in step.get("expect") or []:
        if "key" not in ex or not ({"equals", "contains", "gte"} & set(ex)):
            raise StoryError(f"{label}: each expect needs 'key' and one of equals/contains/gte")
        if ex["key"] not in m.data.get("outputs", []):
            raise StoryError(f"{label}: expect key '{ex['key']}' is not an output of this block ({m.data.get('outputs', [])})")
    step["with"] = params
    return step
