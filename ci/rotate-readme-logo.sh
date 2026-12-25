#!/usr/bin/env bash
# Pick one maintainer logo for the README (rotates every 3 UTC days). Not used in Copier output.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ASSETS="${ROOT}/docs/assets"
DEST="${ASSETS}/readme-logo.svg"

LOGOS=()
while IFS= read -r logo_path; do
  LOGOS+=("${logo_path}")
done < <(find "${ASSETS}" -maxdepth 1 -name 'cookie-monster-*-animated.svg' -print | LC_ALL=C sort)

if ((${#LOGOS[@]} == 0)); then
  echo "no cookie-monster-*-animated.svg files under ${ASSETS}" >&2
  exit 1
fi

epoch_days=$(( $(date -u +%s) / 86400 ))
rotation_slot=$(( epoch_days / 3 ))
index=$(( rotation_slot % ${#LOGOS[@]} ))
selected="${LOGOS[$index]}"

cp "${selected}" "${DEST}"
echo "readme-logo.svg <= $(basename "${selected}") (index ${index} of ${#LOGOS[@]}, UTC day ${epoch_days}, slot ${rotation_slot})"
