#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# First public sync only. Never reset, clean or force-sync an existing checkout.
set -euo pipefail
hub=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
src=${1:-${SRC:-"$HOME/android/halcyon-extras"}}
jobs=${JOBS:-8}
if [[ $# -gt 1 || "$src" != /* || ! "$jobs" =~ ^[1-9][0-9]*$ ]]; then
    echo "Usage: JOBS=8 bash tools/server_fetch_all.sh /absolute/empty/source/root" >&2
    exit 2
fi
for tool in git git-lfs repo python3; do
    command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
mkdir -p -- "$src"
cd -- "$src"
if [[ -n "$(find . -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
    echo "First sync needs an empty directory. See docs/README.md for repeat runs." >&2
    exit 1
fi
repo init -u https://github.com/halcyonproject/manifest -b 17.0 --git-lfs
python3 "$hub/tools/prepare_scout.py" "$PWD" --install-manifest
python3 "$hub/tools/check_manifest.py" "$PWD"
repo sync -c -j"$jobs"
python3 "$hub/tools/prepare_scout.py" "$PWD" --apply
python3 "$hub/tools/prepare_scout.py" "$PWD"
