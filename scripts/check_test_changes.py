#!/usr/bin/env python3
"""List the existing tests that a branch removes or alters, and fail unless that was approved.

The check behind CLAUDE.md §5.4: an existing test is not bent to fit new code. It compares the branch
with the commit it left its base at and reports, for everything under ``tests/``: a test, fixture or
helper that is gone or whose code differs (a new skip or expected-failure mark is a difference);
module-level code that differs; a data file that changed or is gone. It also reports a ``pragma: no
cover`` added under ``src/`` or ``scripts/``. New tests, import changes, comments, docstrings and
layout are not findings.

    python3 scripts/check_test_changes.py --base origin/main [--approved]

Exit code 0 when there is nothing to report or ``--approved`` is given, 1 otherwise.
"""

from __future__ import annotations

import argparse
import ast
import subprocess
import sys
from pathlib import Path

TEST_ROOT = "tests"
SOURCE_ROOTS = ("src", "scripts")
PRAGMA = "pragma: no cover"


def _without_docstring(body: list[ast.stmt]) -> list[ast.stmt]:
    first = body[0] if body else None
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return body[1:]
    return body


def _other_statements(body: list[ast.stmt]) -> list[str]:
    skipped = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    return [ast.dump(node) for node in _without_docstring(body) if not isinstance(node, skipped)]


def definitions(source: str) -> dict[str, str]:
    """Each function and method of a module, by dotted name, as text that changes when its code does."""
    found: dict[str, str] = {}

    def visit(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                decorators = [ast.dump(d) for d in node.decorator_list]
                code = [ast.dump(s) for s in _without_docstring(node.body)]
                found[prefix + node.name] = repr((decorators, ast.dump(node.args), code))
            elif isinstance(node, ast.ClassDef):
                header = [ast.dump(d) for d in (*node.decorator_list, *node.bases, *node.keywords)]
                found[prefix + node.name] = repr((header, _other_statements(node.body)))
                visit(node.body, prefix + node.name + ".")

    visit(ast.parse(source).body, "")
    return found


def module_level_code(source: str) -> list[str]:
    """Module statements other than imports, definitions and the docstring."""
    return _other_statements(ast.parse(source).body)


def compare_test_module(base_source: str, head_source: str | None) -> list[str]:
    """What an existing test module lost or had altered; ``head_source`` is None for a deleted file."""
    before = definitions(base_source)
    if head_source is None:
        return [f"removed: {name}" for name in before]
    after = definitions(head_source)
    findings = [f"removed: {name}" for name in before if name not in after]
    findings += [
        f"changed: {name}" for name in before if name in after and before[name] != after[name]
    ]
    if module_level_code(base_source) != module_level_code(head_source):
        findings.append("changed: module-level code")
    return findings


def added_pragmas(base_source: str, head_source: str) -> int:
    return max(0, head_source.count(PRAGMA) - base_source.count(PRAGMA))


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout


def collect_findings(repo: Path, base: str) -> dict[str, list[str]]:
    """Findings by path, comparing HEAD with the commit where it left ``base``."""
    fork = _git(repo, "merge-base", base, "HEAD").strip()
    findings: dict[str, list[str]] = {}
    status = _git(
        repo, "diff", "--name-status", "-M", "--diff-filter=MDR", fork, "HEAD", "--", TEST_ROOT
    )
    for line in status.splitlines():
        code, old, *rest = line.split("\t")
        new = None if code == "D" else (rest[0] if rest else old)
        label = old if new in (None, old) else f"{old} -> {new}"
        if not old.endswith(".py"):
            moved_unchanged = code == "R100"
            found = (
                [] if moved_unchanged else [f"{'removed' if new is None else 'changed'}: data file"]
            )
        else:
            head_source = None if new is None else _git(repo, "show", f"HEAD:{new}")
            found = compare_test_module(_git(repo, "show", f"{fork}:{old}"), head_source)
        if found:
            findings[label] = found
    changed = _git(
        repo, "diff", "--name-only", "--diff-filter=M", fork, "HEAD", "--", *SOURCE_ROOTS
    )
    for path in changed.splitlines():
        count = added_pragmas(
            _git(repo, "show", f"{fork}:{path}"), _git(repo, "show", f"HEAD:{path}")
        )
        if count:
            findings[path] = [f"added: {count} x '{PRAGMA}'"]
    return findings


def report(findings: dict[str, list[str]], approved: bool) -> str:
    if not findings:
        return "### Existing tests: none removed or altered\n"
    lines = ["### Existing tests removed or altered (CLAUDE.md 5.4)", ""]
    for path in sorted(findings):
        lines.append(f"- `{path}`")
        lines += [f"  - {item}" for item in findings[path]]
    verdict = (
        "Approved by the operator's label on this pull request."
        if approved
        else "Not approved. Each item needs the operator's decision; see CLAUDE.md 5.4."
    )
    return "\n".join([*lines, "", verdict, ""])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, help="the branch this one will merge into")
    parser.add_argument("--approved", action="store_true", help="the operator approved the list")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    findings = collect_findings(args.repo, args.base)
    print(report(findings, args.approved))
    return 1 if findings and not args.approved else 0


if __name__ == "__main__":
    sys.exit(main())
