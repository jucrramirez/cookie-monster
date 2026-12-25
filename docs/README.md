# cookie-monster documentation

Documentation for the **cookie-monster** Copier template repository: generating projects, operating generated repos, and maintaining the template.

## Choose your path

| I want to… | Open |
| --- | --- |
| **Generate** a new Python project from the template | [Template usage](template-usage.md) |
| **Understand** modes, layout, and constraints | [Template design](template-design.md) |
| **Maintain** this repository | [Repository README](../README.md#contributing) |

## Pages

| Page | What it covers |
| --- | --- |
| [Template usage](template-usage.md) | `uvx copier copy` from a Git URL (no local clone), Copier answers, `copier update`, and checks in generated projects |
| [Template design](template-design.md) | Production vs exploratory layout, safety rules, verification, and release scripts |

## Generated projects

Child projects receive their own `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/`, and tooling from `template/`. They do not include this maintainer `docs/` tree. After generation, start from the project `README.md` and `CONTRIBUTING.md`.

## Repository layout

| Path | Role |
| --- | --- |
| `copier.yml` | Copier questions, validation, and mode-specific excludes |
| `template/` | Jinja sources rendered into generated projects |
| `tests/` | Integration tests that run `uvx copier copy` into temporary directories |
| `docs/` | Maintainer documentation (this index) |
