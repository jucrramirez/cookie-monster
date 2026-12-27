#!/usr/bin/env bash
# One-time GitHub setup: create develop from main and protect main.
set -euo pipefail

usage() {
  echo "usage: $0 [<github-repo-url-or-owner/repo>]" >&2
}

normalize_repo() {
  local input="$1"
  input="${input%.git}"
  input="${input%/}"
  if [[ "$input" =~ ^https?://github\.com/([^/]+)/([^/]+)$ ]]; then
    printf '%s/%s\n' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}"
  elif [[ "$input" =~ ^git@github\.com:([^/]+)/([^/]+)$ ]]; then
    printf '%s/%s\n' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}"
  elif [[ "$input" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
    printf '%s\n' "$input"
  else
    return 1
  fi
}

if [[ $# -gt 1 ]]; then
  usage
  exit 2
fi

if ! command -v gh >/dev/null 2>&1; then
  echo "gh CLI is required. Install it from https://cli.github.com/ and run: gh auth login" >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "gh is not authenticated. Run: gh auth login" >&2
  exit 1
fi

if [[ $# -eq 0 ]]; then
  if ! repo="$(gh repo view --json nameWithOwner --jq '.nameWithOwner' 2>/dev/null)"; then
    usage
    exit 1
  fi
else
  if ! repo="$(normalize_repo "$1")"; then
    echo "Could not parse repository '$1'. Use a GitHub URL or owner/repo." >&2
    exit 1
  fi
fi

if ! is_private="$(gh repo view "$repo" --json isPrivate --jq '.isPrivate' 2>&1)"; then
  echo "Could not read repository ${repo}: ${is_private}" >&2
  exit 1
fi

if [[ "$is_private" == "true" ]]; then
  echo "Repository ${repo} is private; skipping branch protection." >&2
  echo "Branch protection on the GitHub Free plan requires a public repository (private repos need GitHub Pro)." >&2
  exit 2
fi

if gh api "repos/${repo}/git/ref/heads/develop" >/dev/null 2>&1; then
  echo "Branch develop already exists in ${repo}."
else
  if ! main_sha="$(gh api "repos/${repo}/git/ref/heads/main" --jq '.object.sha' 2>/dev/null)"; then
    echo "Branch main was not found in ${repo}." >&2
    exit 1
  fi
  gh api --method POST "repos/${repo}/git/refs" \
    -f ref="refs/heads/develop" \
    -f sha="${main_sha}" >/dev/null
  echo "Created develop from main in ${repo}."
fi

gh api --method PUT "repos/${repo}/branches/main/protection" --input - >/dev/null <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["quality"]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": {
    "required_approving_review_count": 0
  },
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON

echo "Protected main in ${repo}: pull requests and the quality status check are required."
