from sentinel.cli import main

def test_blocks_and_validate_bad(tmp_path, capsys):
    p = tmp_path / "bad.yaml"; p.write_text("story: x\ntitle: X\nsteps:\n  - use: nope/nothing\n")
    assert main(["validate", str(p)]) == 1
    assert "unknown block" in capsys.readouterr().out


def test_set_values_keep_their_type_numbers_and_booleans():
    from sentinel.cli import _sets
    assert _sets(["a=3", "b=2.5", "c=true", "d=False", "e=text"]) == {"a": 3, "b": 2.5, "c": True, "d": False, "e": "text"}
