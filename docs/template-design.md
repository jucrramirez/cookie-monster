# Dual-mode template design

Cookie-monster is one Copier template with two mutually exclusive generated layouts. This page is the maintained summary for contributors; it replaces ad hoc agent-generated planning notes.

[← Documentation index](README.md)

## Goals

- Copier renders only the `template/` subdirectory; maintainer paths such as `docs/assets/` (animated logos and `readme-logo.svg`) are never copied into generated projects. README logo rotation (every 3 UTC days) is handled by `ci/rotate-readme-logo.sh` and `.github/workflows/rotate-readme-logo.yml`.
- One template, two modes: `production` and `exploratory`.
- Python version comes from Copier (`python_version`) and must appear in `.python-version`, `requires-python`, and Ruff target settings.
- Generated projects use **uv** only (no pip/venv/poetry/conda).
- Copier YAML is allowed; **runtime project-variable YAML is not generated** in either mode.

## Generated layout

### Common

- `src/<package>/`, `tests/`, `docs/`, `CHANGELOG.md`, `CONTRIBUTING.md`, `ci/release.sh`, `scripts/quality.sh`, `scripts/bootstrap.sh`, `scripts/setup-github.sh`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `.github/dependabot.yml`, `.env.example`, `.copier-answers.yml`.
- Version checks: `bash ci/release.sh check-consistency` (pyproject, uv.lock, CHANGELOG, `__version__`); PR CI runs `check-bump` against the base branch.
- Dependabot tracks `uv` (updating `pyproject.toml` and `uv.lock`) and GitHub Actions, targeting `develop`; CI runs on pushes to `main` and `develop`.
- `scripts/setup-github.sh` validates repository visibility via `gh`, creates `develop` from `main`, and protects `main` (pull request + `quality` status check). On GitHub Free this requires a public repository; private repositories are skipped with a message.
- `scripts/bootstrap.sh` runs as a Copier post-copy task with the destination path and `git_remote`/`github_repository`: it initializes `main` and commits new repositories, invokes interactive `gh auth login` when needed, creates a public GitHub repository and pushes `main` when missing, pushes `main` when the repository exists without it, and skips GitHub setup when `gh` is unavailable or the repository is private.
- .copier-answers.yml is reused only after the `use_copier_answers` prompt confirms; declining removes the file and uses fresh defaults.

### Production only

No `notebooks/`, `files/`, notebook dependencies, notebook hooks, or notebook bootstrap code.

### Exploratory only

- `notebooks/starter.ipynb`, `notebooks/README.md`
- `files/datasets/`, `files/tmp/`, `files/exports/`
- `src/<package>/paths.py`, `src/<package>/notebook.py`
- Dev dependencies `jupyterlab`, `ipykernel`, `nbstripout`; nbstripout pre-commit hook

## Safety

- End users run `uvx copier copy` against the template **Git URL**; a local clone is only needed to develop the template.
- Non-empty destinations are allowed after an explicit `confirm_overwrite` prompt warning that files may be replaced; Copier still asks before overwriting individual conflicting files unless `--overwrite` is passed.
- GitHub setup never fails the copy: unavailable `gh`, private repositories, and repository creation/push failures are skipped with a message.
- Existing `.copier-answers.yml` values are only reused after the `use_copier_answers` prompt; declining removes the file and uses fresh defaults.
- No Sonar or domain-specific manuals tooling in generated projects.

## Verification

```bash
bash ci/quality.sh
```

Release tagging uses `bash ci/release.sh check-consistency` (not legacy `scripts/ci/` paths). GitHub Actions live under `.github/workflows/`.
