from sentinel.cli import main

def test_blocks_and_validate_bad(tmp_path, capsys):
    p = tmp_path / "bad.yaml"; p.write_text("story: x\ntitle: X\nsteps:\n  - use: nope/nothing\n")
    assert main(["validate", str(p)]) == 1
    assert "unknown block" in capsys.readouterr().out
