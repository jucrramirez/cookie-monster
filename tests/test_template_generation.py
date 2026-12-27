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
    assert (target / ".github/dependabot.yml").exists()
    assert (target / "scripts/bootstrap.sh").exists()
    assert (target / "scripts/setup-github.sh").exists()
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


def test_github_repository_defaults_from_git_remote(*, tmp_path: Path) -> None:
    target = tmp_path / STANDARD_SCENARIO.project_name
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
            "--data",
            "git_remote=https://github.com/acme/derived-repo.git",
            "--skip-tasks",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    changelog = (target / "CHANGELOG.md").read_text()
    assert "https://github.com/acme/derived-repo/compare/" in changelog
    answers = (target / ".copier-answers.yml").read_text()
    assert "github_repository: acme/derived-repo" in answers


def test_project_name_defaults_from_git_remote(*, tmp_path: Path) -> None:
    target = tmp_path / "generated"
    result = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--data",
            "project_mode=production",
            "--data",
            f"python_version={STANDARD_SCENARIO.python_version}",
            "--data",
            "git_remote=git@github.com:acme/My_Derived.Repo.git",
            "--skip-tasks",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    answers = (target / ".copier-answers.yml").read_text()
    assert "project_name: my-derived-repo" in answers
    assert "package_name: my_derived_repo" in answers
    assert "github_repository: acme/My_Derived.Repo" in answers
    assert 'name = "my-derived-repo"' in (target / "pyproject.toml").read_text()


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


def test_nonempty_target_can_be_overwritten_when_confirmed(*, tmp_path: Path) -> None:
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
            "--overwrite",
            "--data",
            f"project_name={STANDARD_SCENARIO.project_name}",
            "--data",
            f"package_name={STANDARD_SCENARIO.package_name}",
            "--data",
            "project_mode=production",
            "--data",
            f"python_version={STANDARD_SCENARIO.python_version}",
            "--data",
            "confirm_overwrite=true",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert keep_file.read_text() == "preserve me"
    assert (target / "pyproject.toml").exists()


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
    assert "branches: [main, develop]" in ci
    dependabot = (target / ".github/dependabot.yml").read_text()
    assert 'package-ecosystem: "uv"' in dependabot
    assert 'package-ecosystem: "github-actions"' in dependabot
    assert 'target-branch: "develop"' in dependabot
    readme = (target / "README.md").read_text()
    for command in (
        "brew install gh",
        "sudo pacman -S github-cli",
        "sudo dnf install gh",
        "sudo apt update && sudo apt install gh",
        "scripts/setup-github.sh",
    ):
        assert command in readme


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
    assert "--keep-id" in pre_commit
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


def test_setup_github_script_visibility_and_branch_setup(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    stub_dir = tmp_path / "bin"
    stub_dir.mkdir()
    log_path = tmp_path / "gh.log"
    stub = stub_dir / "gh"
    stub.write_text(
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'echo "$*" >> "$GH_LOG"',
                'if [[ "$1" == "auth" && "$2" == "status" ]]; then exit 0; fi',
                'if [[ "$1" == "repo" && "$2" == "view" ]]; then',
                '  if [[ "$3" == *private* ]]; then echo "true"; else echo "false"; fi',
                "  exit 0",
                "fi",
                'if [[ "$1" == "api" ]]; then',
                '  if [[ "$*" == *"git/ref/heads/develop"* ]]; then exit 1; fi',
                '  if [[ "$*" == *"git/ref/heads/main"* ]]; then echo "main-sha"; exit 0; fi',
                '  if [[ "$*" == *"git/refs"* ]]; then exit 0; fi',
                '  if [[ "$*" == *"branches/main/protection"* ]]; then cat >/dev/null; exit 0; fi',
                "fi",
                "exit 0",
                "",
            ]
        )
    )
    stub.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = str(stub_dir) + os.pathsep + env.get("PATH", "")
    env["GH_LOG"] = str(log_path)

    private_result = subprocess.run(
        ["bash", "scripts/setup-github.sh", "https://github.com/acme/private-repo"],
        cwd=target,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert private_result.returncode != 0
    assert "private" in (private_result.stdout + private_result.stderr).lower()
    assert "branches/main/protection" not in log_path.read_text()

    log_path.unlink()
    public_result = subprocess.run(
        ["bash", "scripts/setup-github.sh", "git@github.com:acme/public-repo.git"],
        cwd=target,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert public_result.returncode == 0, public_result.stdout + public_result.stderr
    public_calls = log_path.read_text()
    assert "repo view acme/public-repo" in public_calls
    assert "git/refs" in public_calls
    assert "refs/heads/develop" in public_calls
    assert "branches/main/protection" in public_calls


def test_bootstrap_script_initializes_git_and_skips_private_repo(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    work = tmp_path / "existing-repo"
    work.mkdir()
    (work / "README.md").write_text("existing\n")
    stub_dir = tmp_path / "gh-bin"
    stub_dir.mkdir()
    log_path = tmp_path / "bootstrap-gh.log"
    stub = stub_dir / "gh"
    stub.write_text(
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'echo "$*" >> "$GH_LOG"',
                'if [[ "$1" == "auth" && "$2" == "status" ]]; then exit 0; fi',
                'if [[ "$1" == "repo" && "$2" == "view" ]]; then echo "true"; exit 0; fi',
                "exit 0",
                "",
            ]
        )
    )
    stub.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = str(stub_dir) + os.pathsep + env.get("PATH", "")
    env["GH_LOG"] = str(log_path)
    env["GIT_AUTHOR_NAME"] = "Test User"
    env["GIT_AUTHOR_EMAIL"] = "test@example.com"
    env["GIT_COMMITTER_NAME"] = "Test User"
    env["GIT_COMMITTER_EMAIL"] = "test@example.com"

    result = subprocess.run(
        [
            "bash",
            str(target / "scripts/bootstrap.sh"),
            str(work),
            "https://github.com/acme/private-repo",
            "",
        ],
        cwd=work,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "private" in result.stderr.lower()
    branch = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=work,
        text=True,
        capture_output=True,
        check=True,
    )
    assert branch.stdout.strip() == "main"
    log = subprocess.run(
        ["git", "log", "--oneline", "-1"],
        cwd=work,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "Initial commit" in log.stdout
    assert "branches/main/protection" not in log_path.read_text()


def test_copier_relative_destination_runs_bootstrap(*, tmp_path: Path) -> None:
    target_name = STANDARD_SCENARIO.project_name
    result = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--data",
            f"project_name={target_name}",
            "--data",
            f"package_name={STANDARD_SCENARIO.package_name}",
            "--data",
            "project_mode=production",
            "--data",
            f"python_version={STANDARD_SCENARIO.python_version}",
            str(REPO_ROOT),
            target_name,
        ],
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / target_name / ".git").is_dir()
    assert "Destination path" not in result.stdout + result.stderr


def test_copier_answers_can_be_reused_or_removed(*, tmp_path: Path) -> None:
    target = tmp_path / STANDARD_SCENARIO.project_name
    base_data = [
        "--data",
        f"project_name={STANDARD_SCENARIO.project_name}",
        "--data",
        f"package_name={STANDARD_SCENARIO.package_name}",
        "--data",
        "project_mode=production",
        "--data",
        f"python_version={STANDARD_SCENARIO.python_version}",
    ]
    first = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--skip-tasks",
            *base_data,
            "--data",
            "author_name=Previous Author",
            "--data",
            "author_email=previous@example.com",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert first.returncode == 0, first.stdout + first.stderr

    keep = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--overwrite",
            "--skip-tasks",
            "--data",
            "use_copier_answers=true",
            "--data",
            "confirm_overwrite=true",
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert keep.returncode == 0, keep.stdout + keep.stderr
    answers = (target / ".copier-answers.yml").read_text()
    assert "author_name: Previous Author" in answers
    assert "author_email: previous@example.com" in answers

    discard = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--overwrite",
            "--data",
            "use_copier_answers=false",
            "--data",
            "confirm_overwrite=true",
            *base_data,
            str(REPO_ROOT),
            str(target),
        ],
        cwd=tmp_path,
        check=False,
    )
    assert discard.returncode == 0, discard.stdout + discard.stderr
    assert not (target / ".copier-answers.yml").exists()


def test_bootstrap_creates_public_repo_and_configures_github(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    work = tmp_path / "new-repo"
    work.mkdir()
    (work / "README.md").write_text("new repo\n")
    stub_dir = tmp_path / "gh-bin"
    stub_dir.mkdir()
    log_path = tmp_path / "create-gh.log"
    created_path = tmp_path / "created"
    stub = stub_dir / "gh"
    stub.write_text(
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'echo "$*" >> "$GH_LOG"',
                'if [[ "$1" == "auth" && "$2" == "status" ]]; then exit 0; fi',
                'if [[ "$1" == "repo" && "$2" == "view" ]]; then',
                '  if [[ ! -f "$GH_CREATED" ]]; then exit 1; fi',
                '  if [[ "$*" == *"--json isPrivate"* ]]; then echo "false"; fi',
                "  exit 0",
                "fi",
                'if [[ "$1" == "repo" && "$2" == "create" ]]; then touch "$GH_CREATED"; exit 0; fi',
                'if [[ "$1" == "api" ]]; then',
                '  if [[ "$*" == *"git/ref/heads/develop"* ]]; then exit 1; fi',
                '  if [[ "$*" == *"branches/main/protection"* ]]; then cat >/dev/null; exit 0; fi',
                '  if [[ "$*" == *"git/ref/heads/main"* ]]; then echo "main-sha"; exit 0; fi',
                "  exit 0",
                "fi",
                "exit 0",
                "",
            ]
        )
    )
    stub.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = str(stub_dir) + os.pathsep + env.get("PATH", "")
    env["GH_LOG"] = str(log_path)
    env["GH_CREATED"] = str(created_path)
    env["GIT_AUTHOR_NAME"] = "Test User"
    env["GIT_AUTHOR_EMAIL"] = "test@example.com"
    env["GIT_COMMITTER_NAME"] = "Test User"
    env["GIT_COMMITTER_EMAIL"] = "test@example.com"

    result = subprocess.run(
        [
            "bash",
            str(target / "scripts/bootstrap.sh"),
            str(work),
            "https://github.com/acme/new-repo",
            "",
        ],
        cwd=work,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert created_path.exists()
    calls = log_path.read_text()
    assert "repo create acme/new-repo --public --source=. --remote=origin --push" in calls
    assert "refs/heads/develop" in calls
    assert "branches/main/protection" in calls


def test_bootstrap_pushes_main_when_remote_repo_has_no_main(*, tmp_path: Path) -> None:
    target = HARNESS.copy_template(tmp_path=tmp_path, mode="production", scenario=STANDARD_SCENARIO)
    work = tmp_path / "existing-repo"
    work.mkdir()
    (work / "README.md").write_text("existing\n")
    remote = tmp_path / "remote.git"
    stub_dir = tmp_path / "gh-bin"
    stub_dir.mkdir()
    log_path = tmp_path / "push-gh.log"
    stub = stub_dir / "gh"
    stub.write_text(
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'echo "$*" >> "$GH_LOG"',
                'if [[ "$1" == "auth" && "$2" == "status" ]]; then exit 0; fi',
                'if [[ "$1" == "repo" && "$2" == "view" ]]; then',
                '  if [[ "$*" == *"--json isPrivate"* ]]; then echo "false"; fi',
                "  exit 0",
                "fi",
                'if [[ "$1" == "api" ]]; then',
                '  if [[ "$*" == *"git/ref/heads/develop"* ]]; then exit 1; fi',
                '  if [[ "$*" == *"git/ref/heads/main"* ]]; then',
                '    if git --git-dir "$GH_REMOTE" show-ref --verify --quiet refs/heads/main; then',
                '      echo "main-sha"; exit 0',
                "    fi",
                "    exit 1",
                "  fi",
                '  if [[ "$*" == *"branches/main/protection"* ]]; then cat >/dev/null; exit 0; fi',
                "  exit 0",
                "fi",
                "exit 0",
                "",
            ]
        )
    )
    stub.chmod(0o755)
    env = os.environ.copy()
    env["PATH"] = str(stub_dir) + os.pathsep + env.get("PATH", "")
    env["GH_LOG"] = str(log_path)
    env["GH_REMOTE"] = str(remote)
    env["GIT_AUTHOR_NAME"] = "Test User"
    env["GIT_AUTHOR_EMAIL"] = "test@example.com"
    env["GIT_COMMITTER_NAME"] = "Test User"
    env["GIT_COMMITTER_EMAIL"] = "test@example.com"
    subprocess.run(["git", "init", "--bare", str(remote)], check=True, capture_output=True)
    subprocess.run(["git", "init", "-b", "main"], cwd=work, check=True, capture_output=True)
    subprocess.run(["git", "add", "."], cwd=work, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=work,
        check=True,
        capture_output=True,
        env=env,
    )
    subprocess.run(
        [
            "git",
            "config",
            f"url.{remote.as_uri()}.insteadOf",
            "https://github.com/acme/existing-repo.git",
        ],
        cwd=work,
        check=True,
        capture_output=True,
    )

    result = subprocess.run(
        [
            "bash",
            str(target / "scripts/bootstrap.sh"),
            str(work),
            "https://github.com/acme/existing-repo.git",
            "",
        ],
        cwd=work,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    has_main = subprocess.run(
        ["git", f"--git-dir={remote}", "show-ref", "--verify", "--quiet", "refs/heads/main"],
        check=False,
    )
    assert has_main.returncode == 0
    assert "branches/main/protection" in log_path.read_text()


def test_project_name_defaults_from_destination_without_git_remote(*, tmp_path: Path) -> None:
    target_name = "my-blank-destination"
    result = HARNESS.run(
        cmd=[
            "uvx",
            "copier",
            "copy",
            "--trust",
            "--defaults",
            "--skip-tasks",
            "--data",
            "project_mode=production",
            "--data",
            f"python_version={STANDARD_SCENARIO.python_version}",
            str(REPO_ROOT),
            target_name,
        ],
        cwd=tmp_path,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    answers = (tmp_path / target_name / ".copier-answers.yml").read_text()
    assert f"project_name: {target_name}" in answers
    assert "package_name: my_blank_destination" in answers
