from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

import pytest

pytestmark = pytest.mark.core

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_ROOTS = (REPO_ROOT / "tests",)


@dataclass(frozen=True, slots=True)
class ConventionViolation:
    path: Path
    line: int
    message: str


class PythonConventionAuditor:
    def __init__(self, *, roots: tuple[Path, ...]) -> None:
        self._roots = roots

    def collect_violations(self) -> list[ConventionViolation]:
        violations: list[ConventionViolation] = []
        for root in self._roots:
            if not root.exists():
                continue
            for path in sorted(root.rglob("*.py")):
                if path.name == "test_python_conventions.py":
                    continue
                violations.extend(self._audit_file(path=path))
            if root.name == "src" or (root / "utils.py").exists():
                utils_path = root / "utils.py"
                if utils_path.exists():
                    violations.append(
                        ConventionViolation(
                            path=utils_path,
                            line=1,
                            message="generic utils module is not allowed",
                        )
                    )
        return violations

    def _audit_file(self, *, path: Path) -> list[ConventionViolation]:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        visitor = _ConventionVisitor(path=path)
        visitor.visit(tree)
        return visitor.violations


class _ConventionVisitor(ast.NodeVisitor):
    def __init__(self, *, path: Path) -> None:
        self._path = path
        self.violations: list[ConventionViolation] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node=node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node=node)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id == "print":
            self.violations.append(
                ConventionViolation(
                    path=self._path,
                    line=node.lineno,
                    message="print() is not allowed; use logging",
                )
            )
        self.generic_visit(node)

    def _check_function(self, *, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if node.name.startswith("test_"):
            return
        args = node.args
        positional = list(args.posonlyargs) + list(args.args)
        if node.name == "__init__":
            positional = positional[1:]
        if positional and not args.kwonlyargs and args.vararg is None:
            self.violations.append(
                ConventionViolation(
                    path=self._path,
                    line=node.lineno,
                    message="parameters must be keyword-only (use * in the signature)",
                )
            )
        if args.defaults:
            self.violations.append(
                ConventionViolation(
                    path=self._path,
                    line=node.lineno,
                    message="default parameter values are not allowed",
                )
            )
        if args.kw_defaults and any(default is not None for default in args.kw_defaults):
            self.violations.append(
                ConventionViolation(
                    path=self._path,
                    line=node.lineno,
                    message="default keyword parameter values are not allowed",
                )
            )
        self._check_annotation(node=args, lineno=node.lineno)

    def _check_annotation(self, *, node: ast.AST, lineno: int) -> None:
        for child in ast.walk(node):
            if isinstance(child, ast.Name) and child.id == "Any":
                self.violations.append(
                    ConventionViolation(
                        path=self._path,
                        line=lineno,
                        message="Any is not allowed in type annotations",
                    )
                )
            if (
                isinstance(child, ast.Attribute)
                and isinstance(child.value, ast.Name)
                and child.value.id == "typing"
                and child.attr == "Any"
            ):
                self.violations.append(
                    ConventionViolation(
                        path=self._path,
                        line=lineno,
                        message="Any is not allowed in type annotations",
                    )
                )


def test_python_sources_follow_conventions() -> None:
    auditor = PythonConventionAuditor(roots=AUDIT_ROOTS)
    violations = auditor.collect_violations()
    if not violations:
        return
    lines = [
        f"{item.path.relative_to(REPO_ROOT)}:{item.line}: {item.message}" for item in violations
    ]
    raise AssertionError("Python convention violations:\n" + "\n".join(lines))
