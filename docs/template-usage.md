# Cookie-monster template usage

Use Copier to create a project from the **cookie-monster** template. You do **not** need to clone this repository: point Copier at the Git URL, answer the questions (or pass `--data`), and keep only the generated project.

[← Documentation index](README.md)

## Generate a project (recommended)

Requires [uv](https://docs.astral.sh/uv/) (for `uvx`). Copier downloads the template into its cache; your machine keeps the **output directory only**.

Interactive (Copier prompts for `project_name`, `project_mode`, Python version, and optional metadata):

```bash
uvx copier copy --trust https://github.com/jucrramirez/cookie-monster.git ./my-app
```

Use `./my-app` or any **empty** directory (or a new path Copier can create). The destination must not contain other files.

Pin a release tag or branch when you want a fixed template revision:

```bash
uvx copier copy --trust --vcs-ref v0.1.0 https://github.com/jucrramirez/cookie-monster.git ./my-app
```

Shorthand GitHub URL:

```bash
uvx copier copy --trust gh:jucrramirez/cookie-monster ./my-app
```

### Non-interactive example

```bash
uvx copier copy --trust --defaults \
  --data project_name=my-app \
  --data project_mode=production \
  --data python_version=3.15 \
  --data github_repository=acme/my-app \
  https://github.com/jucrramirez/cookie-monster.git ./my-app
```

Set `project_mode` to `exploratory` for notebooks and JupyterLab. Set `github_repository` to your `owner/repo` on GitHub so `CHANGELOG.md` gets comparison links.

### Copier questions

| Question | Purpose |
| --- | --- |
| `project_name` | Kebab-case directory and distribution name |
| `package_name` | Python import name (defaults from `project_name`) |
| `project_mode` | `production` or `exploratory` |
| `python_version` | Minimum Python for the generated project (default `3.15`) |
| `author_name` / `author_email` | Optional `pyproject.toml` authors |
| `git_remote` | Optional remote URL recorded for your workflow |
| `github_repository` | Optional `owner/repo` for changelog release links |

Answers are saved in the generated `.copier-answers.yml` together with the template URL so `uvx copier update` can fetch changes later.

## Generate from a local clone (maintainers)

When developing the template itself, copy from a checkout that contains `copier.yml` and `template/`:

```bash
uvx copier copy --trust /path/to/cookie-monster /path/to/empty/target-dir
```

This path is what integration tests in the template repository use.

## Modes

- **production** — `src/` package, tests, docs, CI, and pre-commit only. No notebooks or notebook tooling.
- **exploratory** — same baseline plus `notebooks/starter.ipynb`, `files/` data directories, path helpers, **JupyterLab**, `ipykernel`, and `nbstripout`.

## GitHub setup in generated projects

Generated projects include `.github/dependabot.yml` for `uv` (Dependabot updates `pyproject.toml` and rebuilds `uv.lock` when needed) and GitHub Actions. Dependabot pull requests target `develop`.

Install the [GitHub CLI (`gh`)](https://cli.github.com/) (`brew install gh` on macOS, `sudo pacman -S github-cli` on Arch, `sudo dnf install gh` on Fedora, `sudo apt update && sudo apt install gh` on Debian/Ubuntu), then run:

```bash
gh auth login
bash scripts/setup-github.sh https://github.com/OWNER/REPO
```

The script verifies the repository is public (branch protection on GitHub Free requires a public repository), creates `develop` from `main`, and protects `main` (pull requests and the CI `quality` check required).

## Update an existing project

From inside a **generated** project (Copier reads `.copier-answers.yml` and re-downloads the template if needed):

```bash
uvx copier update
```

Review the diff before committing; resolve conflicts the same way as any template update.

## Local checks in a generated project

```bash
uv sync --group dev
bash ci/release.sh check-consistency
bash scripts/quality.sh
```

`scripts/quality.sh` runs the full gate (including version consistency). Pull requests must bump semver in `pyproject.toml` and add a matching `CHANGELOG.md` section; CI runs `bash ci/release.sh check-bump`. See generated `CONTRIBUTING.md`.
