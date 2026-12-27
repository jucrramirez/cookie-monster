# Changelog

All notable changes to the **cookie-monster** Copier template repository are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Dual-mode Copier template (`production`, `exploratory`) under `template/` with integration tests.
- Mode-conditional CI, pre-commit, exploratory notebook scaffold, and `.env.example` for generated projects.
- Full quality toolchain for the template repo and generated projects: Ruff, mypy, complexipy, import-linter, pip-audit, convention tests, and coverage gates.
- Maintainer documentation (`docs/template-usage.md`, `docs/template-design.md`) and repository `CHANGELOG.md`.
- Generated `.github/dependabot.yml` for `uv` (updates `pyproject.toml` and `uv.lock`) and GitHub Actions, targeting `develop`.
- Generated `scripts/setup-github.sh` that validates public repository visibility, creates `develop`, and protects `main`; `gh` installation instructions added to generated and repository READMEs.
- Generated CI runs on pushes to both `main` and `develop`.

### Changed

- Template repository harness `pyproject.toml` and `.env.example` (no longer manuals-parser artifacts).

[Unreleased]: https://github.com/jucrramirez/cookie-monster/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/jucrramirez/cookie-monster/releases/tag/v0.1.0
