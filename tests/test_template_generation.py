from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass(frozen=True, slots=True)
class TemplateScenario:
    python_version: str
    project_name: str
    package_name: str


class CopierHarness:
    """Run Copier and subprocess checks for template integration tests."""

    def __init__(self, *, repo_root: Path) -> None:
        self._template_src = str(repo_root)

    def run(
        self,
        *,
        cmd: list[str],
        cwd: Path,
        check: bool,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.pop("VIRTUAL_ENV", None)
        env["PATH"] = str(Path.home() / ".local/bin") + os.pathsep + env.get("PATH", "")
        return subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            check=check,
        )

    def copy_template(
        self,
        *,
        tmp_path: Path,
        mode: str,
        scenario: TemplateScenario,
    ) -> Path:
        target = tmp_path / scenario.project_name
        result = self.run(
            cmd=[
                "uvx",
                "copier",
                "copy",
                "--trust",
                "--defaults",
                "--data",
                f"project_name={scenario.project_name}",
                "--data",
                f"package_name={scenario.package_name}",
                "--data",
                f"project_mode={mode}",
                "--data",
                f"python_version={scenario.python_version}",
                self._template_src,
                str(target),
            ],
            cwd=tmp_path,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        return target


REPO_ROOT = Path(__file__).resolve().parents[1]
HARNESS = CopierHarness(repo_root=REPO_ROOT)
STANDARD_SCENARIO = TemplateScenario(
    python_version="3.15",
    project_name="demo-project",
    package_name="demo_project",
)
QUALITY_SCENARIO = TemplateScenario(
    python_version="3.15",
    project_name="demo-project",
    package_name="demo_project",
)


@pytest.mark.parametrize("mode", ["production", "exploratory"])
def test_generation_records_answers_and_common_files(*, tmp_path: Path, mode: str) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode=mode, scenario=STANDARD_SCENARIO)
    answers = target / ".copier-answers.yml"
    assert answers.exists()
    text = answers.read_text()
    assert f"project_mode: {mode}" in text
    assert (
        "python_version: '3.15'" in text
        or 'python_version: "3.15"' in text
        or "python_version: 3.15" in text
    )
    assert (target / "pyproject.toml").exists()
    assert (target / ".python-version").read_text().strip() == "3.15"
    assert (target / "src/demo_project/__init__.py").exists()
    assert (target / "tests/test_smoke.py").exists()
    assert (target / "tests/unit/test_python_conventions.py").exists()
    assert (target / ".pre-commit-config.yaml").exists()
    assert (target / ".github/workflows/ci.yml").exists()
    assert (target / ".github/workflows/release.yml").exists()
    assert (target / "ci/release.sh").exists()
    assert (target / "CHANGELOG.md").exists()
    assert (target / "CONTRIBUTING.md").exists()
    assert (target / "scripts/quality.sh").exists()
    assert (target / ".env.example").exists()
    assert not (target / "docs" / "assets").exists()
    assert not list(target.rglob("cookie-monster-*-animated.svg"))
    assert not (target / "docs" / "assets" / "readme-logo.svg").exists()
    example_env = (target / ".env.example").read_text()
    assert "RAW_MANUALS" not in example_env
    assert "MANUALS_PARSER" not in example_env


def test_custom_python_version_propagates(*, tmp_path: Path) -> None:
    scenario = TemplateScenario(
        python_version="3.16",
        project_name=STANDARD_SCENARIO.project_name,
        package_name=STANDARD_SCENARIO.package_name,
    )
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=scenario)
    assert (target / ".python-version").read_text().strip() == "3.16"
    pyproject = (target / "pyproject.toml").read_text()
    assert 'requires-python = ">=3.16"' in pyproject


@pytest.mark.parametrize("mode", ["production", "exploratory"])
def test_no_runtime_project_variable_yaml(*, tmp_path: Path, mode: str) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode=mode, scenario=STANDARD_SCENARIO)
    forbidden = [
        target / "config/config.yaml",
        target / "config/config.yml",
        target / "config.yaml",
        target / "config.yml",
    ]
    assert not any(path.exists() for path in forbidden)
    yaml_files = [
        path
        for path in target.rglob("*.y*ml")
        if path.name not in {".copier-answers.yml", ".pre-commit-config.yaml"}
        and ".github" not in path.parts
    ]
    assert yaml_files == []


def test_nonempty_target_is_not_overwritten(*, tmp_path: Path) -> None:
    target = tmp_path / STANDARD_SCENARIO.project_name
    target.mkdir()
    keep_file = target / "keep.txt"
    keep_file.write_text("preserve me")
    result = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--data",
            f"project_name={STANDARD_SCENARIO.project_name}",
            "--data",
            f"package_name={STANDARD_SCENARIO.package_name}",
            "--data",
            "project_mode=production",
            "--data",
            f"python_version={STANDARD_SCENARIO.python_version}",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert keep_file.read_text() == "preserve me"
    assert result.returncode != 0 or not (target / "pyproject.toml").exists()


@pytest.mark.parametrize("mode", ["production", "exploratory"])
def test_tooling_common_without_sonar(*, tmp_path: Path, mode: str) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode=mode, scenario=STANDARD_SCENARIO)
    pyproject = (target / "pyproject.toml").read_text()
    pre_commit = (target / ".pre-commit-config.yaml").read_text()
    ci = (target / ".github/workflows/ci.yml").read_text()
    for text in (pyproject, pre_commit, ci):
        assert "sonar" not in text.lower()
    assert "pre-commit" in pyproject
    assert "pytest" in pyproject
    assert "ruff" in pyproject
    assert "ruff" in pre_commit
    assert "scripts/quality.sh" in ci
    assert "ci/release.sh check-consistency" in ci
    assert "check-bump" in ci
    release_ci = (target / ".github/workflows/release.yml").read_text()
    assert "ci/release.sh check-consistency" in release_ci
    assert "complexipy" in pre_commit
    assert "mypy" in pre_commit


def test_production_has_no_notebook_tooling(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    pyproject = (target / "pyproject.toml").read_text()
    pre_commit = (target / ".pre-commit-config.yaml").read_text()
    ci = (target / ".github/workflows/ci.yml").read_text()
    assert "jupyterlab" not in pyproject
    assert "ipykernel" not in pyproject
    assert "nbstripout" not in pyproject
    assert "nbstripout" not in pre_commit
    assert "Notebook tooling" not in ci
    assert not (target / "notebooks").exists()
    assert not (target / "files").exists()
    assert not (target / "src/demo_project/paths.py").exists()
    assert not (target / "src/demo_project/notebook.py").exists()


def test_exploratory_includes_notebook_layout(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(
        tmp_path=tmp_path, mode="exploratory", scenario=STANDARD_SCENARIO
    )
    pyproject = (target / "pyproject.toml").read_text()
    pre_commit = (target / ".pre-commit-config.yaml").read_text()
    assert "jupyterlab" in pyproject
    assert "ipykernel" in pyproject
    assert "nbstripout" in pyproject
    assert "nbstripout" in pre_commit
    assert (target / "notebooks/starter.ipynb").exists()
    assert (target / "notebooks/README.md").exists()
    assert (target / "files/datasets").is_dir()
    assert (target / "files/tmp").is_dir()
    assert (target / "files/exports").is_dir()
    assert (target / "src/demo_project/paths.py").exists()
    assert (target / "src/demo_project/notebook.py").exists()

    notebook = json.loads((target / "notebooks/starter.ipynb").read_text())
    assert notebook["nbformat"] == 4
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        assert cell.get("outputs") == []
        assert cell.get("execution_count") is None
    source_text = "".join(line for cell in notebook["cells"] for line in cell.get("source", []))
    assert "NotebookSession.start" in source_text
    assert "logger.info" in source_text
    assert "print(" not in source_text
    assert "```mermaid" in source_text
    assert "<details>" in source_text
    assert "from demo_project.paths import" in source_text
    assert "config.yaml" not in source_text

    example_env = (target / ".env.example").read_text()
    assert "EXAMPLE_API_KEY" in example_env


@pytest.mark.parametrize("mode", ["production", "exploratory"])
def test_generated_project_passes_quality_commands(*, tmp_path: Path, mode: str) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode=mode, scenario=QUALITY_SCENARIO)
    init_git = HARNESS.run(cmd=["git", "init"], cwd=target, check=False)
    assert init_git.returncode == 0, init_git.stdout + init_git.stderr
    pyproject = (target / "pyproject.toml").read_text()
    assert "complexipy" in pyproject
    assert "import-linter" in pyproject
    assert "mypy" in pyproject
    assert "pip-audit" in pyproject
    quality = HARNESS.run(cmd=["bash", "scripts/quality.sh"], cwd=target, check=False)
    assert quality.returncode == 0, quality.stdout + quality.stderr


def test_production_env_example_omits_exploratory_secrets(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    example_env = (target / ".env.example").read_text()
    assert "EXAMPLE_API_KEY" not in example_env
