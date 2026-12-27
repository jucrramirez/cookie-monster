#!/usr/bin/env bash
# Post-copy bootstrap: initialize local git, then configure GitHub when possible.
set -uo pipefail

dst_path="${1:-$PWD}"
git_remote="${2:-}"
github_repository="${3:-}"

warn() { printf 'warning: %s\n' "$*" >&2; }
note() { printf '%s\n' "$*"; }

if [[ ! -d "$dst_path" ]]; then
  warn "Destination path '$dst_path' does not exist; skipping repository setup."
  exit 0
fi
cd "$dst_path" || exit 0

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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

commit_if_needed() {
  if [[ -z "$(git status --porcelain 2>/dev/null)" ]]; then
    note "Nothing to commit."
    return 0
  fi
  if ! git var GIT_AUTHOR_IDENT >/dev/null 2>&1 || ! git var GIT_COMMITTER_IDENT >/dev/null 2>&1; then
    warn "Git user.name/user.email not configured; skipping initial commit."
    return 0
  fi
  git add .
  if git commit -m "Initial commit" >/dev/null; then
    note "Created initial commit."
  else
    warn "Could not create initial commit; commit the generated files manually."
  fi
}

if ! command -v git >/dev/null 2>&1; then
  warn "git is not installed; skipping local repository setup."
elif git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  if git rev-parse --verify HEAD >/dev/null 2>&1; then
    note "Existing git repository detected; leaving changes uncommitted."
  else
    commit_if_needed
  fi
else
  if git init -b main >/dev/null 2>&1; then
    commit_if_needed
  else
    warn "Could not initialize a git repository; run 'git init -b main' manually."
  fi
fi

github_target="${git_remote:-$github_repository}"
if [[ -z "$github_target" ]]; then
  note "No git_remote or github_repository provided; skipping GitHub setup."
  exit 0
fi

if ! command -v gh >/dev/null 2>&1; then
  note "gh CLI not installed; skipping GitHub setup. Install it and run 'bash scripts/setup-github.sh ${github_target}' later."
  exit 0
fi

if ! gh auth status >/dev/null 2>&1; then
  if [[ -t 0 && -t 1 ]]; then
    note "Authenticating with GitHub..."
    if ! gh auth login; then
      warn "gh authentication failed; skipping GitHub setup. Run 'gh auth login' and 'bash scripts/setup-github.sh ${github_target}' later."
      exit 0
    fi
  else
    warn "gh is not authenticated and no interactive terminal is available; skipping GitHub setup."
    exit 0
  fi
fi

repo="$(normalize_repo "$github_target" 2>/dev/null || true)"
if [[ -z "$repo" ]]; then
  warn "Could not parse GitHub repository '$github_target'; skipping GitHub setup."
  exit 0
fi

if ! gh repo view "$repo" >/dev/null 2>&1; then
  note "Creating public GitHub repository ${repo}..."
  if ! gh repo create "$repo" --public --source=. --remote=origin --push >/dev/null; then
    warn "Could not create or push repository ${repo}; skipping GitHub setup."
    exit 0
  fi
  note "Created ${repo} and pushed main."
else
  if ! gh api "repos/${repo}/git/ref/heads/main" >/dev/null 2>&1; then
    if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
      warn "No local commit to push to ${repo}; skipping GitHub setup."
      exit 0
    fi
    if ! git remote get-url origin >/dev/null 2>&1; then
      git remote add origin "https://github.com/${repo}.git"
    fi
    note "Pushing main to ${repo}..."
    if ! git push -u origin HEAD:main >/dev/null; then
      warn "Could not push main to ${repo}; skipping GitHub setup."
      exit 0
    fi
    note "Pushed main to ${repo}."
  fi
fi

setup_status=0
bash "${SCRIPT_DIR}/setup-github.sh" "$github_target" || setup_status=$?
if [[ "$setup_status" -eq 0 ]]; then
  note "GitHub setup complete."
elif [[ "$setup_status" -eq 2 ]]; then
  note "GitHub setup skipped."
else
  warn "GitHub setup skipped; run 'bash scripts/setup-github.sh ${github_target}' after the repository exists and main is pushed."
fi
