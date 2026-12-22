#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Narrow, read-only checks on a developer's already booted test device.
set -euo pipefail
if [[ $# -gt 1 ]]; then
    echo "Usage: bash tools/device_status.sh [adb-serial]" >&2
    exit 2
fi
device=(adb)
if [[ $# -eq 1 ]]; then
    device+=(-s "$1")
fi
property() {
    "${device[@]}" shell getprop "$1" | tr -d '\r'
}
product=$(property ro.product.device)
if [[ "$product" != scout ]]; then
    echo "Expected ro.product.device=scout. Select a matching test device." >&2
    exit 1
fi
version=$(property ro.halcyon.version)
release=$(property ro.build.version.release)
variant=$(property ro.build.type)
booted=$(property sys.boot_completed)
slot=$(property ro.boot.slot_suffix)
policy=$("${device[@]}" shell getenforce | tr -d '\r')
printf 'Device %s • Halcyon %s • Android %s • %s\nBoot completed %s • slot %s • SELinux %s\n' \
    "$product" "$version" "$release" "$variant" "$booted" "$slot" "$policy"
if [[ "$version" != 17.0 || "$release" != 17 || "$booted" != 1 ||
      ! "$slot" =~ ^_[ab]$ || "$policy" != Enforcing || ! "$variant" =~ ^(user|userdebug)$ ]]; then
    echo "Unexpected boot state. Review the hardware checklist." >&2
    exit 1
fi
