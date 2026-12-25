# Documentation

Cookie-monster is a Copier template repository. These pages describe how to use and change the template.

## Generate and operate

- [Template usage](template-usage.md) — `uvx copier copy`, answers, updates, and checks in generated projects.

## Maintain the template

- [Template design](template-design.md) — modes, generated layout, and constraints.

## Repository layout

| Path | Role |
| --- | --- |
| `copier.yml` | Copier questions, validation, and mode-specific excludes |
| `template/` | Jinja sources rendered into generated projects |
| `tests/` | Integration tests that run `uvx copier copy` into temporary directories |
| `docs/` | Human-facing documentation for this repository |

Generated projects receive their own `README.md`, `docs/`, and tooling from `template/`; they do not include this maintainer tree.