"""Tests for scripts/check_test_changes.py (the check behind CLAUDE.md 5.4)."""

from __future__ import annotations

import subprocess

import pytest

import check_test_changes as guard

_BASE = '''"""Module docstring."""

import math

LIMIT = 1e-6


def helper(x):
    return x + 1


@pytest.fixture
def value():
    return 3


def test_sum(value):
    """Adds."""
    assert helper(value) == 4


class TestGroup:
    scale = 2

    def test_inside(self):
        assert math.sqrt(4) == 2
'''


def _findings(head: str | None) -> list[str]:
    return guard.compare_test_module(_BASE, head)


def test_identical_module_has_no_findings():
    assert _findings(_BASE) == []


def test_added_test_is_not_a_finding():
    assert _findings(_BASE + "\n\ndef test_new():\n    assert True\n") == []


def test_changed_import_is_not_a_finding():
    assert _findings(_BASE.replace("import math", "import math\nimport os")) == []


def test_changed_docstring_and_comment_are_not_findings():
    head = _BASE.replace('"""Adds."""', '"""Adds one. Pins ADR-0099."""  # a comment')
    assert _findings(head) == []


def test_reformatted_code_is_not_a_finding():
    assert (
        _findings(_BASE.replace("assert helper(value) == 4", "assert (helper( value ) == 4)")) == []
    )


def test_deleted_test_is_reported():
    head = _BASE.replace(
        'def test_sum(value):\n    """Adds."""\n    assert helper(value) == 4\n', ""
    )
    assert _findings(head) == ["removed: test_sum"]


def test_renamed_test_is_reported_as_removed():
    assert _findings(_BASE.replace("def test_sum", "def test_total")) == ["removed: test_sum"]


def test_weakened_assertion_is_reported():
    assert _findings(_BASE.replace("== 4", ">= 4")) == ["changed: test_sum"]


def test_added_skip_mark_is_reported():
    head = _BASE.replace("def test_sum", "@pytest.mark.skip\ndef test_sum")
    assert _findings(head) == ["changed: test_sum"]


def test_changed_fixture_is_reported():
    assert _findings(_BASE.replace("return 3", "return 4")) == ["changed: value"]


def test_changed_helper_is_reported():
    assert _findings(_BASE.replace("return x + 1", "return x + 2")) == ["changed: helper"]


def test_changed_method_is_reported():
    assert _findings(_BASE.replace("math.sqrt(4) == 2", "math.sqrt(4) > 1")) == [
        "changed: TestGroup.test_inside"
    ]


def test_changed_class_attribute_is_reported():
    assert _findings(_BASE.replace("scale = 2", "scale = 3")) == ["changed: TestGroup"]


def test_loosened_module_tolerance_is_reported():
    assert _findings(_BASE.replace("1e-6", "1e-2")) == ["changed: module-level code"]


def test_deleted_module_reports_every_definition():
    assert _findings(None) == [
        "removed: helper",
        "removed: value",
        "removed: test_sum",
        "removed: TestGroup",
        "removed: TestGroup.test_inside",
    ]


def test_module_without_docstring_is_compared():
    assert guard.compare_test_module("X = 1\n", "X = 2\n") == ["changed: module-level code"]


def test_added_pragmas_counts_only_additions():
    assert guard.added_pragmas("a\n", "a  # pragma: no cover\n") == 1


def test_removed_pragma_is_not_counted():
    assert guard.added_pragmas("a  # pragma: no cover\n", "a\n") == 0


def test_report_without_findings_says_so():
    assert "none removed or altered" in guard.report({}, approved=False)


def test_report_lists_findings_and_is_not_approved():
    text = guard.report({"tests/test_a.py": ["removed: test_x"]}, approved=False)
    assert "`tests/test_a.py`" in text and "removed: test_x" in text and "Not approved" in text


def test_report_records_approval():
    assert "Approved by the operator" in guard.report(
        {"tests/test_a.py": ["removed: test_x"]}, approved=True
    )


def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def _commit(repo, message):
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", message)


@pytest.fixture
def repo(tmp_path):
    """A repository whose branch ``work`` has left ``main``, with nothing changed yet."""
    _git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "tests").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("def test_one():\n    assert 1 + 1 == 2\n")
    (tmp_path / "tests" / "test_b.py").write_text("def test_two():\n    assert 2 + 2 == 4\n")
    (tmp_path / "tests" / "reference.csv").write_text("1.0,2.0\n")
    (tmp_path / "tests" / "other.csv").write_text("5.0\n")
    (tmp_path / "src" / "module.py").write_text("def f(x):\n    return x\n")
    _commit(tmp_path, "base")
    _git(tmp_path, "checkout", "-q", "-b", "work")
    return tmp_path


def test_branch_that_only_adds_passes(repo):
    (repo / "tests" / "test_c.py").write_text("def test_three():\n    assert True\n")
    (repo / "src" / "module.py").write_text("def f(x):\n    return x + 0\n")
    _commit(repo, "add")
    assert guard.collect_findings(repo, "main") == {}
    assert guard.main(["--base", "main", "--repo", str(repo)]) == 0


def test_branch_that_alters_a_test_fails(repo, capsys):
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1 + 1 >= 2\n")
    _commit(repo, "weaken")
    assert guard.main(["--base", "main", "--repo", str(repo)]) == 1
    assert "changed: test_one" in capsys.readouterr().out


def test_approval_lets_an_altered_test_pass(repo):
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1 + 1 >= 2\n")
    _commit(repo, "weaken")
    assert guard.main(["--base", "main", "--repo", str(repo), "--approved"]) == 0


def test_deleted_test_file_and_data_file_are_reported(repo):
    (repo / "tests" / "test_a.py").unlink()
    (repo / "tests" / "reference.csv").unlink()
    _commit(repo, "delete")
    assert guard.collect_findings(repo, "main") == {
        "tests/reference.csv": ["removed: data file"],
        "tests/test_a.py": ["removed: test_one"],
    }


def test_changed_data_file_is_reported(repo):
    (repo / "tests" / "reference.csv").write_text("1.0,2.5\n")
    _commit(repo, "regenerate")
    assert guard.collect_findings(repo, "main") == {"tests/reference.csv": ["changed: data file"]}


def test_moved_files_with_the_same_content_are_not_findings(repo):
    (repo / "tests" / "moved").mkdir()
    _git(repo, "mv", "tests/test_a.py", "tests/moved/test_a.py")
    _git(repo, "mv", "tests/reference.csv", "tests/moved/reference.csv")
    _commit(repo, "move only")
    assert guard.collect_findings(repo, "main") == {}


def test_moved_and_altered_test_is_reported_under_both_paths(repo):
    body = "def test_two():\n    assert 2 + 2 == 4\n\n\ndef test_extra():\n    assert True\n\n\ndef test_more():\n    assert True\n"
    (repo / "tests" / "test_b.py").write_text(body)
    _commit(repo, "grow")
    _git(repo, "checkout", "-q", "main")
    _git(repo, "merge", "-q", "--ff-only", "work")
    _git(repo, "checkout", "-q", "work")
    (repo / "tests" / "moved").mkdir()
    _git(repo, "mv", "tests/test_b.py", "tests/moved/test_b.py")
    (repo / "tests" / "moved" / "test_b.py").write_text(body.replace("== 4", ">= 4"))
    _commit(repo, "move and weaken")
    assert guard.collect_findings(repo, "main") == {
        "tests/test_b.py -> tests/moved/test_b.py": ["changed: test_two"]
    }


def test_added_pragma_in_source_is_reported(repo):
    (repo / "src" / "module.py").write_text("def f(x):\n    return x  # pragma: no cover\n")
    _commit(repo, "pragma")
    assert guard.collect_findings(repo, "main") == {
        "src/module.py": ["added: 1 x 'pragma: no cover'"]
    }


def test_changes_on_the_base_branch_after_the_fork_are_not_findings(repo):
    _git(repo, "checkout", "-q", "main")
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1 + 1 > 0\n")
    _commit(repo, "main moved")
    _git(repo, "checkout", "-q", "work")
    assert guard.collect_findings(repo, "main") == {}
