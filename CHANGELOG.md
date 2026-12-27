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
- Repository `.github/dependabot.yml` for the template repository itself (`uv` and GitHub Actions, targeting `main`).
- `github_repository` defaults to the `owner/repo` slug parsed from a GitHub `git_remote` URL.
- Generated `scripts/setup-github.sh` that validates public repository visibility, creates `develop`, and protects `main`; `gh` installation instructions added to generated and repository READMEs.
- Generated CI runs on pushes to both `main` and `develop`.
- Non-empty destinations (including cloned repositories) are supported with a `confirm_overwrite` warning prompt.
- Generated `scripts/bootstrap.sh` post-copy task initializes git on `main` with an initial commit when needed and automates GitHub setup using the supplied URL, including interactive `gh auth login`, creating a public repository and pushing `main` when missing, and skipping when `gh` is missing, unauthenticated non-interactively, or the repository is private.
- `use_copier_answers` prompt asks first when an existing `.copier-answers.yml` is present; answering no ignores previous answers and removes the file.
- `scripts/setup-github.sh` treats private repositories as a skip with a message (exit code 2) instead of an error before mutation.

### Changed

- Template repository harness `pyproject.toml` and `.env.example` (no longer manuals-parser artifacts).
- Repository `README.md` formats GitHub CLI (`gh`) installation commands in a code block.
- Skip the `github_repository` prompt when the slug is derived from a GitHub `git_remote` URL.
- Clarify `git_remote` and `github_repository` prompt help text with examples.
- Allow repository admins to bypass `main` branch protection (`enforce_admins: false`).
- Ask `git_remote` before `project_name` and derive `project_name` (normalized to kebab-case) and `github_repository` from the URL when possible, skipping those prompts.
- Require Copier 9.19+ so `ask` prompt conditions are honored instead of silently prompting.

### Fixed

- Generated projects pass the `pre-commit` quality gate on first run: normalized trailing newlines in `.env.example`, `CHANGELOG.md`, and `.pre-commit-config.yaml` Jinja templates, stored `notebooks/starter.ipynb` in canonical `nbformat` layout with stable cell IDs, and configured `nbstripout` with `--keep-id` so it does not rewrite them.
- Bootstrap runs correctly when Copier is given a relative destination path.
- `project_name` defaults to the destination directory name when `git_remote` is left blank, instead of failing validation before the prompt.

[Unreleased]: https://github.com/jucrramirez/cookie-monster/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/jucrramirez/cookie-monster/releases/tag/v0.1.0
