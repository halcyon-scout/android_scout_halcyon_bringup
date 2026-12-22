#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Verify the published pins before delegating to the device's Android build wrapper.
set -euo pipefail
action=${2:-check}
if [[ $# -lt 1 || $# -gt 2 || ! "$action" =~ ^(check|ota)$ ]]; then
    echo "Usage: bash tools/build_server/build.sh ANDROID_ROOT [check|ota]" >&2
    exit 2
fi
hub=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
cd -- "$1"
export SCOUT_BUILD_VARIANT=${SCOUT_BUILD_VARIANT:-userdebug}
export WITH_GMS=${WITH_GMS:-false}
export SCOUT_SCOUTDROP=${SCOUT_SCOUTDROP:-false}
export SCOUT_CSOT_HDR=${SCOUT_CSOT_HDR:-false}
unset WITH_ADB_INSECURE
python3 "$hub/tools/prepare_scout.py" "$PWD"
# build.sh runs --ready, validates lunch, runs m nothing and optionally mka carthage.
exec bash device/motorola/scout/halcyon/build.sh "$action"
