# Halcyon 17.0 installation status for Scout

**No verified installable build is available from this bring-up.** GitHub's source ZIP contains development files. Do not sideload it, flash individual images from this project or relock the bootloader onto this unverified build.

## Target

The intended test device is the Motorola Edge 60 Fusion, codename `scout`. The reference is XT2503-2 RETIN with stock firmware `A171VCH.41-15`. Other regions, firmware revisions and panel variants still need validation. A matching model name alone is insufficient.

If you already use ADB with a trusted computer, these read-only commands can help identify your current device and firmware.

```bash
adb shell getprop ro.product.device
adb shell getprop ro.product.model
adb shell getprop ro.build.fingerprint
adb shell getprop ro.boot.slot_suffix
```

## Installation and updates

There is no approved upgrade path from stock or LineageOS. Do not assume recovery images, signing keys or update packages are interchangeable. An OS change can erase data. Keep a verified backup and a tested Motorola restoration path for the exact variant before planning any installation.

A release needs an exact build filename, verified signing identity, checksum, supported firmware, recovery procedure and documented data-retention behavior. Wait for a hardware-tested procedure specific to that release. No recovery, wipe or sideload command has been qualified here.

## For developers

Use the [source build guide](docs/README.md), [offline package checks](docs/release.md) and [hardware test plan](docs/validation.md). After an independently authorized lab installation, `tools/device_status.sh` can read the current boot state. Record install failures privately with the build ID, firmware and first failing step. Remove serial numbers and personal information before sharing any diagnostics.
