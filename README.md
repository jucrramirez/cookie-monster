# cookie-monster

Copier template that scaffolds Python projects in **production** or **exploratory** mode, using uv for environments and dependencies.

Apache-2.0 — see [LICENSE](LICENSE). See [CHANGELOG](CHANGELOG.md) for template releases.

```mermaid
flowchart LR
  A[cookie-monster repo] -->|uvx copier copy| B[Empty target dir]
  B --> C{project_mode}
  C -->|production| D[src + tests + CI]
  C -->|exploratory| E[D + notebooks + files/]
```

## Overview

One template under `template/`, selected by root `copier.yml`. Answers such as `python_version` and `project_mode` are stored in each generated project as `.copier-answers.yml`. The destination directory must be empty; Copier rejects non-empty targets.

## Features

- **production** — `src/` package, tests, docs placeholder, pre-commit, and GitHub Actions CI without notebook tooling.
- **exploratory** — production baseline plus `notebooks/starter.ipynb`, `files/` workspaces, path helpers, JupyterLab, `ipykernel`, and `nbstripout`.
- Configurable Python version propagated to `.python-version`, `requires-python`, and Ruff target settings.

## Quick start (generate a project)

```bash
uvx copier copy --trust . /path/to/empty/my-project
```

Non-interactive example and update instructions are in [docs/template-usage.md](docs/template-usage.md).

## Develop this template

```bash
bash ci/quality.sh
```

`ci/quality.sh` runs the full maintainer gate (Ruff, mypy, complexipy, convention tests, pip-audit, Copier integration tests). Optional locally: `uv run pre-commit run --all-files`. Generated projects use the same rule set via `template/scripts/quality.sh.jinja`.

## Repository structure

| Path | Purpose |
| --- | --- |
| `copier.yml` | Template metadata, questions, and mode-specific file excludes |
| `template/` | Files rendered into new projects (Jinja suffix `.jinja`) |
| `tests/test_template_generation.py` | Copier integration and generated-project smoke checks |
| `ci/` | Maintainer scripts (`quality.sh`, `release.sh`) used by `.github/workflows/` |
| `.github/workflows/` | GitHub Actions for pull requests and version tags |
| `docs/` | Usage and design documentation ([index](docs/README.md)) |

## Documentation

- [Template usage](docs/template-usage.md)
- [Template design](docs/template-design.md)
- [Documentation index](docs/README.md)

## Contributing

Work happens on the **template repository**, not on a generated child project.

1. Change Jinja sources under `template/` and questions or excludes in `copier.yml`.
2. Extend `tests/test_template_generation.py` when behavior or generated layout changes.
3. Run `uv run pytest tests/test_template_generation.py -q` before opening a pull request.
4. Update [CHANGELOG.md](CHANGELOG.md) under `[Unreleased]` for user-visible template changes.

Agent-generated planning files (for example under `docs/superpowers/`) are local-only and gitignored; keep durable design notes in [docs/template-design.md](docs/template-design.md).

## License

[LICENSE](LICENSE) (Apache-2.0).