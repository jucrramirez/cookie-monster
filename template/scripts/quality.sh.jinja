#!/usr/bin/env bash
# Quality gate for local dev and CI. import-linter resolves the src layout via PYTHONPATH=src.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f uv.lock ]]; then
  uv lock
fi
uv sync --group dev --locked

bash ci/release.sh check-consistency

UV=(uv run --locked --no-sync)

"${UV[@]}" ruff format
"${UV[@]}" ruff check
"${UV[@]}" mypy
"${UV[@]}" complexipy
PYTHONPATH=src "${UV[@]}" lint-imports
"${UV[@]}" pytest tests/unit/test_python_conventions.py -m core -q
"${UV[@]}" pytest --cov=src --cov-fail-under=90 --cov-report=term-missing -q
"${UV[@]}" pip-audit
"${UV[@]}" pre-commit run --all-files
