import pytest, textwrap
from pathlib import Path
from sentinel.blocks import load_manifest, load_all, Manifest
from sentinel import story as S

GOOD_MANIFEST = """
id: observe/redfish-get
version: 1
plane: observe
kind: observe
status: built
features: [C4]
title_plain: Ask the BMC a question
summary_plain: Fetch a Redfish page.
analogy: Like asking the front desk.
summary_eng: HTTPS GET on bmcweb.
params:
  uri: {type: string, default: /redfish/v1}
  count: {type: integer, minimum: 1, default: 1}
outputs: [http_status]
requires: [bmc.running]
provides: [redfish.response]
nodes: [bmcweb]
probes: [redfish]
"""

def mk(tmp_path, text, name="observe/redfish-get"):
    plane, n = name.split("/")
    d = tmp_path / "blocks" / plane / n; d.mkdir(parents=True)
    (d / "block.yaml").write_text(textwrap.dedent(text)); return d / "block.yaml"

def cat_with(tmp_path, *texts):
    for t, n in texts: mk(tmp_path, t, n)
    return load_all(tmp_path)

def test_manifest_loads(tmp_path):
    assert load_manifest(mk(tmp_path, GOOD_MANIFEST)).id == "observe/redfish-get"

def test_manifest_missing_field(tmp_path):
    bad = GOOD_MANIFEST.replace("analogy: Like asking the front desk.\n", "")
    with pytest.raises(ValueError, match="analogy"):
        load_manifest(mk(tmp_path, bad))

BOOT = GOOD_MANIFEST.replace("observe/redfish-get","system/bmc-boot").replace("plane: observe","plane: system").replace("kind: observe","kind: system").replace("requires: [bmc.running]","requires: []").replace("provides: [redfish.response]","provides: [bmc.running]")

def write_story(tmp_path, steps, extra=""):
    p = tmp_path / "s.yaml"
    p.write_text(f"story: t\ntitle: T\n{extra}steps:\n{steps}"); return p

def test_story_ok_and_vars(tmp_path):
    cat = cat_with(tmp_path, (BOOT, "system/bmc-boot"), (GOOD_MANIFEST, "observe/redfish-get"))
    p = write_story(tmp_path, "  - use: system/bmc-boot\n  - use: observe/redfish-get\n    with: {uri: '${u}'}\n    expect: [{key: http_status, equals: 200}]\n", "vars: {u: /redfish/v1/Chassis}\n")
    r = S.load(p, {"u": "/x"}, cat)
    assert r["steps"][1]["with"]["uri"] == "/x"

def test_story_requires_not_met(tmp_path):
    cat = cat_with(tmp_path, (BOOT, "system/bmc-boot"), (GOOD_MANIFEST, "observe/redfish-get"))
    p = write_story(tmp_path, "  - use: observe/redfish-get\n")
    with pytest.raises(S.StoryError, match="step 1 .*needs .*bmc.running"):
        S.load(p, None, cat)

def test_story_unknown_block_and_bad_param(tmp_path):
    cat = cat_with(tmp_path, (BOOT, "system/bmc-boot"), (GOOD_MANIFEST, "observe/redfish-get"))
    with pytest.raises(S.StoryError, match="unknown block"):
        S.load(write_story(tmp_path, "  - use: nope/nothing\n"), None, cat)
    with pytest.raises(S.StoryError, match="count"):
        S.load(write_story(tmp_path, "  - use: system/bmc-boot\n  - use: observe/redfish-get\n    with: {count: 0}\n"), None, cat)

def test_planned_block_refused(tmp_path):
    planned = BOOT.replace("status: built", "status: planned")
    cat = cat_with(tmp_path, (planned, "system/bmc-boot"))
    with pytest.raises(S.StoryError, match="planned"):
        S.load(write_story(tmp_path, "  - use: system/bmc-boot\n"), None, cat)

def test_bad_expect_key(tmp_path):
    cat = cat_with(tmp_path, (BOOT, "system/bmc-boot"), (GOOD_MANIFEST, "observe/redfish-get"))
    with pytest.raises(S.StoryError, match="not an output"):
        S.load(write_story(tmp_path, "  - use: system/bmc-boot\n  - use: observe/redfish-get\n    expect: [{key: bogus, equals: 1}]\n"), None, cat)
