#!/usr/bin/env bash
set -euo pipefail
cd "${1:?release directory required}"
shopt -s nullglob
files=(*.zip)
[[ ${#files[@]} -eq 4 ]]
for version in 12.0 12.0.4 12.1.4 12.2; do
  matches=(ghidra_"${version}"_*.zip)
  [[ ${#matches[@]} -eq 1 ]]
done
sha256sum "${files[@]}" > SHA256SUMS
