# Cookie-monster template usage

Generate a new project from the **cookie-monster repository root** (the directory that contains `copier.yml` and `template/`). This is not the same as running Copier inside a project that was already generated from the template.

[← Documentation index](README.md)

## Generate a project

```bash
uvx copier copy --trust /path/to/cookie-monster /path/to/empty/target-dir
```

Answer `project_mode` with `production` or `exploratory`, and set `python_version` if you do not want the default `3.15`.

Non-interactive example:

```bash
uvx copier copy --trust --defaults \
  --data project_name=my-app \
  --data project_mode=production \
  --data python_version=3.15 \
  --data github_repository=acme/my-app \
  /path/to/cookie-monster ./my-app
```

The destination directory must not exist or must be empty. Copier refuses to copy into a non-empty folder.

## Modes

- **production** — `src/` package, tests, docs, CI, and pre-commit only. No notebooks or notebook tooling.
- **exploratory** — same baseline plus `notebooks/starter.ipynb`, `files/` data directories, path helpers, **JupyterLab**, `ipykernel`, and `nbstripout`.

## Update an existing project

From inside a generated project:

```bash
uvx copier update
```

## Local checks in a generated project

```bash
uv sync
bash ci/release.sh check-consistency
bash scripts/quality.sh
```

`scripts/quality.sh` runs the full gate (including version consistency). Pull requests must bump semver in `pyproject.toml` and add a matching `CHANGELOG.md` section; CI runs `bash ci/release.sh check-bump`. See generated `CONTRIBUTING.md`.