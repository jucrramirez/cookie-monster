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

- `src/<package>/`, `tests/`, `docs/`, `CHANGELOG.md`, `CONTRIBUTING.md`, `ci/release.sh`, `scripts/quality.sh`, `scripts/setup-github.sh`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `.github/dependabot.yml`, `.env.example`, `.copier-answers.yml`.
- Version checks: `bash ci/release.sh check-consistency` (pyproject, uv.lock, CHANGELOG, `__version__`); PR CI runs `check-bump` against the base branch.
- Dependabot tracks `uv` (updating `pyproject.toml` and `uv.lock`) and GitHub Actions, targeting `develop`; CI runs on pushes to `main` and `develop`.
- `scripts/setup-github.sh` validates repository visibility via `gh`, creates `develop` from `main`, and protects `main` (pull request + `quality` status check). On GitHub Free this requires a public repository.

### Production only

No `notebooks/`, `files/`, notebook dependencies, notebook hooks, or notebook bootstrap code.

### Exploratory only

- `notebooks/starter.ipynb`, `notebooks/README.md`
- `files/datasets/`, `files/tmp/`, `files/exports/`
- `src/<package>/paths.py`, `src/<package>/notebook.py`
- Dev dependencies `jupyterlab`, `ipykernel`, `nbstripout`; nbstripout pre-commit hook

## Safety

- End users run `uvx copier copy` against the template **Git URL**; a local clone is only needed to develop the template.
- Destination directory must be empty before `copier copy`.
- Do not overwrite non-empty targets.
- No Sonar or domain-specific manuals tooling in generated projects.

## Verification

```bash
bash ci/quality.sh
```

Release tagging uses `bash ci/release.sh check-consistency` (not legacy `scripts/ci/` paths). GitHub Actions live under `.github/workflows/`.
