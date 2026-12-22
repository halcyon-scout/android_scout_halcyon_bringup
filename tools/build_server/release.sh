#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Collect a private review record from an existing full archive. No signing or upload.
set -euo pipefail
if [[ $# -ne 3 || "$2" != /* || "$3" != /* ]]; then
    echo "Usage: bash tools/build_server/release.sh ANDROID_ROOT /absolute/ota.zip /new/record-dir" >&2
    exit 2
fi
hub=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
cd -- "$1"
ota=$2
record=$3
umask 077
python3 "$hub/tools/prepare_scout.py" "$PWD" --ready
python3 "$hub/tools/preflash_check.py" "$ota"
mkdir -- "$record"
repo manifest -r -o "$record/resolved.xml"
git -C "$hub" rev-parse HEAD > "$record/hub-revision.txt"
sha256sum "$ota" > "$record/ota.sha256sum"
echo "Private review snapshot saved to $record. Confirm build provenance and signing separately."
