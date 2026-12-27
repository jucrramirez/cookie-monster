# Cookie-monster template usage

Use Copier to create a project from the **cookie-monster** template. You do **not** need to clone this repository: point Copier at the Git URL, answer the questions (or pass `--data`), and keep only the generated project.

[← Documentation index](README.md)

## Generate a project (recommended)

Requires [uv](https://docs.astral.sh/uv/) (for `uvx`). Copier downloads the template into its cache; your machine keeps the **output directory only**.

Interactive (Copier prompts for `git_remote` first; when it is a URL, `project_name` is derived from the repository name, otherwise Copier asks for it. It then prompts for `project_mode`, Python version, and optional metadata):

```bash
uvx copier copy --trust --vcs-ref=main https://github.com/jucrramirez/cookie-monster.git ./my-app
```

Use `./my-app` or an existing initialized/cloned repository (or a new path Copier can create). A non-empty destination triggers a warning and confirmation prompt because existing files may be replaced; answer yes to continue or press Ctrl-C to cancel. Copier also asks before overwriting each existing file unless `--overwrite` is passed.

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

Set `project_mode` to `exploratory` for notebooks and JupyterLab. Set `github_repository` to your `owner/repo` on GitHub so `CHANGELOG.md` gets comparison links; when `git_remote` is a GitHub URL, the slug is parsed from it automatically and this question is skipped. If you pass `git_remote`, `project_name` defaults to the normalized repository name (for example `https://github.com/acme/My-App.git` becomes `my-app`) and is not prompted; pass `--data project_name=...` to override it.

### Copier questions

| Question | Purpose |
| --- | --- |
| `use_copier_answers` | Asked first when the destination already has `.copier-answers.yml`; answering no ignores previous answers and removes the file |
| `confirm_overwrite` | Asked only for non-empty destinations without a usable `.copier-answers.yml`; require `true` to allow replacing files |
| `git_remote` | Optional full Git remote URL passed to `scripts/bootstrap.sh` for GitHub setup, e.g. `https://github.com/acme/my-app.git` or `git@github.com:acme/my-app.git`. The repository name is derived from it when possible |
| `project_name` | Kebab-case directory and distribution name; normalized from the repository name in `git_remote` when possible, otherwise asked (and still overridable with `--data project_name=...`) |
| `package_name` | Python import name (defaults from `project_name`) |
| `project_mode` | `production` or `exploratory` |
| `python_version` | Minimum Python for the generated project (default `3.15`) |
| `author_name` / `author_email` | Optional `pyproject.toml` authors |
| `github_repository` | Optional `owner/repo` slug (not a URL) for changelog release links; derived from a GitHub `git_remote` and skipped when derived |

Answers are saved in the generated `.copier-answers.yml` together with the template URL so `uvx copier update` can fetch changes later. When a destination already has `.copier-answers.yml`, the first prompt asks whether to reuse it; answering no ignores those answers and removes the file.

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

During `copier copy`, `scripts/bootstrap.sh` runs automatically with the destination path and the `git_remote`/`github_repository` answers. It initializes a git repository on `main` and creates an `Initial commit` when needed; an existing repository with commits is left with changes uncommitted. It then checks GitHub when a repository URL/slug was provided: if `gh` is missing or not authenticated without an interactive terminal it skips with a message; in an interactive terminal it runs `gh auth login` as needed. If the GitHub repository does not exist, it creates it as a public repository and pushes `main`; if it exists without `main`, it pushes `main`. Private repositories are skipped because branch protection on GitHub Free requires a public repository. If the repository is public and has `main`, it creates `develop` and protects `main`.

For manual setup after pushing `main` to GitHub, install the [GitHub CLI (`gh`)](https://cli.github.com/) (`brew install gh` on macOS, `sudo pacman -S github-cli` on Arch, `sudo dnf install gh` on Fedora, `sudo apt update && sudo apt install gh` on Debian/Ubuntu), then run:

```bash
gh auth login
bash scripts/setup-github.sh https://github.com/OWNER/REPO
```

The script verifies the repository is public (branch protection on GitHub Free requires a public repository), creates `develop` from `main` if needed, and protects `main` (pull requests and the CI `quality` check required). It exits without changing anything when the repository is private.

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
