<div align="center">

<img src="docs/assets/cookie-monster-floppy.svg" alt="Cookie Monster template logo: floppy disk with a bitten cookie label" width="200" />

# Cookie Monster

Copier template that scaffolds Python projects in **production** or **exploratory** mode with **uv**, quality gates, and semver checks.

![CI](https://github.com/jucrramirez/cookie-monster/actions/workflows/ci.yml/badge.svg)
![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)

Python **≥ 3.15** · [Apache-2.0](LICENSE) · [Changelog](CHANGELOG.md)

</div>

```mermaid
flowchart LR
  A[Template Git URL] -->|uvx copier copy| B[Empty target dir]
  B --> C{project_mode}
  C -->|production| D[src + tests + CI]
  C -->|exploratory| E[D + notebooks + files/]
```

## Overview

One Copier template under `template/`, configured by root `copier.yml`. Answers such as `python_version` and `project_mode` are stored in each generated project as `.copier-answers.yml`. The destination directory must be empty; Copier rejects non-empty targets.

## Features

- **production** — `src/` package, tests, docs placeholder, pre-commit, GitHub Actions, and versioning scripts without notebook tooling.
- **exploratory** — production baseline plus `notebooks/starter.ipynb`, `files/` workspaces, path helpers, JupyterLab, `ipykernel`, and `nbstripout`.
- Configurable Python version propagated to `.python-version`, `requires-python`, and Ruff target settings.
- Generated projects inherit Ruff, mypy, complexipy, import-linter, pip-audit, convention tests, coverage gate, and `ci/release.sh` consistency checks.

## Installation

Maintain or develop this template:

```bash
uv sync --group dev
uv run pre-commit install
```

`pre-commit install` registers the hooks from `.pre-commit-config.yaml` (commit and pre-push).

Requires [uv](https://docs.astral.sh/uv/) and Python 3.15+. Generated projects only need uv; Copier is invoked via `uvx`.

## Usage

Generate a new project **without cloning** this repository (Copier prompts for mode, names, and Python version):

```bash
uvx copier copy --trust https://github.com/jucrramirez/cookie-monster.git ./my-app
```

Only the `./my-app` directory remains on disk; the template is fetched from Git. Non-interactive flags, pinned tags (`--vcs-ref`), updates, and checks in generated projects are in [Template usage](docs/template-usage.md).

## Running tests

```bash
bash ci/quality.sh
```

Runs Ruff, mypy, complexipy, convention tests, pip-audit, and Copier integration tests.

Optional locally:

```bash
uv run pre-commit run --all-files
```

## Results

Passing `ci/quality.sh` means template sources render, generated **production** and **exploratory** layouts match expectations, and a fresh generated project completes `scripts/quality.sh` (including version consistency).

## Repository structure

| Path | Purpose |
| --- | --- |
| `docs/assets/` | Maintainer branding (logo); not part of the Copier `template/` output |
| `copier.yml` | Template metadata, questions, and mode-specific excludes |
| `template/` | Jinja sources rendered into new projects (`.jinja` suffix) |
| `tests/` | Copier integration and generated-project checks |
| `ci/` | Maintainer `quality.sh` and `release.sh` |
| `.github/workflows/` | Pull request CI and release tag verification |
| `docs/` | Usage and design documentation ([index](docs/README.md)) |

## Documentation

- [Documentation index](docs/README.md)
- [Template usage](docs/template-usage.md)
- [Template design](docs/template-design.md)

## Contributing

Work on the **template repository**, not on a generated child project.

1. Change Jinja sources under `template/` and questions or excludes in `copier.yml`.
2. Extend `tests/test_template_generation.py` when behavior or generated layout changes.
3. Run `bash ci/quality.sh` before opening a pull request.
4. Update [CHANGELOG.md](CHANGELOG.md) under `[Unreleased]` for user-visible template changes.

Durable design notes live in [docs/template-design.md](docs/template-design.md).

## License

[LICENSE](LICENSE) (Apache-2.0).
