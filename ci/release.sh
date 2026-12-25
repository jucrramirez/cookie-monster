#!/usr/bin/env bash
# Release helpers: version consistency, bump policy, and GitHub release titles.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

read_project_version() {
  uv run --no-project python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])'
}

read_lock_version() {
  local project_name
  project_name="$(uv run --no-project python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["name"])')"
  uv run --no-project python3 -c "
import tomllib, sys
name = sys.argv[1]
packages = tomllib.load(open('uv.lock', 'rb')).get('package', [])
for package in packages:
    if package.get('name') == name:
        print(package['version'])
        break
else:
    raise SystemExit(f'package {name!r} not found in uv.lock')
" "$project_name"
}

read_changelog_version() {
  awk '/^## \[[0-9]+\.[0-9]+\.[0-9]+\]/ {
    match($0, /[0-9]+\.[0-9]+\.[0-9]+/)
    print substr($0, RSTART, RLENGTH)
    exit
  }' CHANGELOG.md
}

compare_versions() {
  local left="$1" right="$2"
  local -a left_parts right_parts
  IFS=. read -r -a left_parts <<< "$left"
  IFS=. read -r -a right_parts <<< "$right"
  local index
  for index in 0 1 2; do
    if (( 10#${left_parts[index]} < 10#${right_parts[index]} )); then
      echo -1
      return
    fi
    if (( 10#${left_parts[index]} > 10#${right_parts[index]} )); then
      echo 1
      return
    fi
  done
  echo 0
}

cmd_check_consistency() {
  local version lock_version changelog_version status=0
  version="$(read_project_version)"
  lock_version="$(read_lock_version)"
  changelog_version="$(read_changelog_version)"

  if [[ "$lock_version" != "$version" ]]; then
    echo "uv.lock has ${lock_version}, pyproject.toml has ${version}; run: uv lock" >&2
    status=1
  fi
  if [[ -z "$changelog_version" ]]; then
    echo "CHANGELOG.md has no released section yet; skipped changelog version check"
  elif [[ "$changelog_version" != "$version" ]]; then
    echo "CHANGELOG.md latest release is ${changelog_version}, pyproject.toml has ${version}" >&2
    status=1
  fi
  if (( status == 0 )); then
    echo "Version ${version} is consistent across pyproject.toml, uv.lock, and CHANGELOG.md"
  fi
  return "$status"
}

cmd_check_bump() {
  local base_rev="" allow_same=false
  local arg
  for arg in "$@"; do
    case "$arg" in
      --allow-same) allow_same=true ;;
      *) base_rev="$arg" ;;
    esac
  done
  if [[ -z "$base_rev" ]]; then
    echo "usage: $0 check-bump <base-rev> [--allow-same]" >&2
    return 2
  fi

  local head base order
  head="$(read_project_version)"
  base="$(git show "${base_rev}:pyproject.toml" | uv run --no-project python3 -c 'import sys, tomllib; print(tomllib.loads(sys.stdin.read())["project"]["version"])')"
  for version in "$head" "$base"; do
    if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
      echo "version '${version}' is not MAJOR.MINOR.PATCH" >&2
      return 1
    fi
  done

  order="$(compare_versions "$head" "$base")"
  if (( order < 0 )); then
    echo "pyproject.toml version ${head} must not be lower than ${base} at ${base_rev}" >&2
    return 1
  fi
  if (( order == 0 )) && [[ "$allow_same" == false ]]; then
    echo "pyproject.toml version ${head} must be greater than ${base} at ${base_rev}" >&2
    return 1
  fi
  if [[ "$allow_same" == false ]] && git rev-parse -q --verify "refs/tags/v${head}" >/dev/null; then
    echo "tag v${head} already exists" >&2
    return 1
  fi
  echo "version bump ${base} -> ${head}"
}

cmd_resolve_title() {
  local version="${1:?version required}"
  local sha="${2:-HEAD}"
  local tag="v${version}" pr_title="" release_title
  local max_len=200

  if [[ -n "${GH_TOKEN:-}" && -n "${GITHUB_REPOSITORY:-}" ]]; then
    if lookup="$(
      gh api "repos/${GITHUB_REPOSITORY}/commits/${sha}/pulls" \
        --jq '.[0].title // empty' 2>/dev/null
    )"; then
      pr_title="$lookup"
    fi
  fi

  if [[ -z "$pr_title" ]]; then
    pr_title="$(git log -1 --format=%s "$sha" 2>/dev/null || true)"
    pr_title="$(printf '%s' "$pr_title" | sed -E 's/ \(#[0-9]+\)$//')"
  fi

  pr_title="${pr_title//$'\n'/ }"
  pr_title="${pr_title//$'\r'/}"

  release_title="$tag"
  if [[ -n "$pr_title" && "$pr_title" != "$tag" && "$pr_title" != "$version" ]]; then
    release_title="${tag} — ${pr_title}"
  fi
  if ((${#release_title} > max_len)); then
    release_title="${release_title:0:$((max_len - 1))}…"
  fi
  printf '%s\n' "$release_title"
}

usage() {
  echo "usage: $0 check-consistency | check-bump <base-rev> [--allow-same] | resolve-title <version> [sha]" >&2
}

main() {
  local command="${1:-}"
  shift || true
  case "$command" in
    check-consistency) cmd_check_consistency ;;
    check-bump) cmd_check_bump "$@" ;;
    resolve-title) cmd_resolve_title "$@" ;;
    *) usage; return 2 ;;
  esac
}

main "$@"
