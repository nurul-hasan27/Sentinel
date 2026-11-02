"""bench/check-test-claims.py: a quoted test number resolves only when a saved log shows the same number (P09 deviation 33)."""
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parents[2] / "bench" / "check-test-claims.py"
spec = importlib.util.spec_from_file_location("ctc", _p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def test_number_forms_are_read():
    t = "646 passed, 2 skipped; [  PASSED  ] 156 tests.; [==========] 156 tests from 29 test suites ran.; 27 tests: 25 passed first run; 7 passed in 1.27s"
    assert m.numbers(t) == {"646", "156", "25", "7"}


def test_resolved_and_unresolved(tmp_path):
    ev = tmp_path / "evidence"; (ev / "run").mkdir(parents=True)
    (ev / "run" / "make-test.log").write_text("... 662 passed, 2 skipped, 1 warning in 226.81s\n")
    doc = tmp_path / "VERIFY.md"; doc.write_text("make test -> 662 passed\nconsole 27 passed\n")
    res, unres = m.check([doc], ev)
    assert [(d, n) for d, n, _ in res] == [("VERIFY.md", "662")]
    assert unres == [("VERIFY.md", "27")]


def test_a_number_inside_the_doc_itself_does_not_count_as_a_log(tmp_path):
    ev = tmp_path / "evidence"; ev.mkdir()
    (ev / "notes.md").write_text("5 passed")           # markdown is not a raw log
    doc = tmp_path / "R.md"; doc.write_text("5 passed")
    assert m.check([doc], ev)[1] == [("R.md", "5")]


def test_exit_code_is_nonzero_when_anything_is_unresolved(tmp_path, monkeypatch):
    doc = tmp_path / "R.md"; doc.write_text("123456 passed")
    assert m.main([str(doc)]) == 1


def test_suite_name_must_match_the_log(tmp_path):
    """'C++ sanitizers 156 passed' must not resolve to a plain cpp test log with the same number (review fix 1)."""
    ev = tmp_path / "evidence"; ev.mkdir()
    (ev / "cpp-test.log").write_text("[==========] 156 tests from 29 test suites ran.\n")
    doc = tmp_path / "V.md"; doc.write_text("C++ sanitizers 156 passed\n")
    assert m.check([doc], ev)[1] == [("V.md", "156")]
    (ev / "cpp-sanitize.log").write_text("[==========] 156 tests from 29 test suites ran.\n")
    res, unres = m.check([doc], ev)
    assert not unres and res[0][2].endswith("cpp-sanitize.log")
