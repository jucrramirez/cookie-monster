#!/usr/bin/env bash
# Template repository quality gate (local and GitHub Actions).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

uv sync --locked --group dev

UV=(uv run --locked --no-sync)

"${UV[@]}" ruff format --check tests
"${UV[@]}" ruff check tests
"${UV[@]}" mypy tests
"${UV[@]}" complexipy
"${UV[@]}" pytest tests/unit/test_python_conventions.py -m core -q
"${UV[@]}" pip-audit
"${UV[@]}" pytest tests/test_template_generation.py -q
