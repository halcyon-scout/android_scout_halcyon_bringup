# Halcyon 17.0 with Scout Extras

**Motorola Edge 60 Fusion · scout · Android 17 · Unofficial**

[Build guide](docs/README.md) · [Source manifest](manifest/scout.xml) · [Patches](docs/patches.md) · [Test results](docs/validation.md) · [Release checklist](docs/release.md) · [Installation status](INSTALL-halcyon-17.0.md)

This repository brings the public Scout device tree, platform fixes and build checks together for Halcyon. It follows the layout of the [Scout LineageOS bring-up](https://github.com/motorola-scout/android_scout_lineage_bringup/tree/8bcceeeb57d20e09dba957163dede9ac1d7223a4). The **`scout-extras-17.0`** branch pairs the new device app with its matching SystemUI code. The [baseline bring-up](https://github.com/halcyon-scout/android_scout_halcyon_bringup/tree/halcyon-17.0) remains on `halcyon-17.0`.

Open the [Scout Extras guide](https://github.com/halcyon-scout/android_device_motorola_scout/blob/d0a6b98c9d0d2e889a71e330e3f3ac520dbecdd9/docs/SCOUT_EXTRAS.md) for controls, permissions and on-device tests. The panel shows battery and thermal readings. It includes cutout alerts, smart charging, Game Space with optional offline suggestions, double-wave shortcuts, recent access to the camera, microphone and clipboard and a secondary always-on clock with optional weather and music.

> **Development status**
>
> Offline tests and patch checks pass. Full Android compilation, signing, installation and hardware testing are pending. This repository has no flashable release. The private Motorola vendor and kernel packages stay outside the public sync.

## Start a public checkout

Use a Linux Android build host with Git, Git LFS, Repo, Python 3.10+, a JDK 17+ and a C++17 compiler. Keep this hub outside the Android checkout. The first sync requires an empty or new directory and downloads the Halcyon source tree.

```bash
export HUB="$HOME/scout-extras-bringup"
export SRC="$HOME/android/halcyon-extras"
git clone --single-branch --branch scout-extras-17.0 https://github.com/halcyon-scout/android_scout_halcyon_bringup.git "$HUB"
python3 -B -m unittest discover -s "$HUB/tools/tests" -v
JOBS=8 bash "$HUB/tools/server_fetch_all.sh" "$SRC"
python3 "$HUB/tools/check_scout_product.py" "$SRC"
python3 "$HUB/tools/test_scout_ux.py" "$SRC"
```

The first command after cloning runs the hub tests offline. The sync script initializes [Halcyon 17.0](https://github.com/halcyonproject/manifest/tree/17.0), installs **one** local manifest and validates all 13 Scout pins. It checks three prepared forks and applies the remaining six patches as local detached commits. A second preparation run verifies the result. Keep the standalone device manifests out of this workspace.

## Project map

| Source | Android path | Role |
| --- | --- | --- |
| [Device tree](https://github.com/halcyon-scout/android_device_motorola_scout/tree/d0a6b98c9d0d2e889a71e330e3f3ac520dbecdd9) | `device/motorola/scout` | Scout Extras app, product, board, overlays, SELinux, VINTF and preparation tools |
| [Framework](https://github.com/halcyon-scout/frameworks_base/tree/d84a32c821bf2b047f1fcb4adb82cbe8d7d83e8c) | `frameworks/base` | SystemUI alerts, gestures, ambient clock, fingerprint, panel, charging, audio and lights |
| [Media](https://github.com/halcyon-scout/frameworks_av/tree/1290d8779c9ba77ef8404dd1961ef1a7e1d0c190) | `frameworks/av` | Dolby, audio routing, spatializer and camera |
| [MediaTek](https://github.com/halcyon-scout/hardware_mediatek/tree/1bd5c6142ffed2b195f2733b9a2e6461eddbbef0) | `hardware/mediatek` | USB gadget teardown and controller selection |
| [Six local changes](docs/patches.md) | Native framework, three hardware projects, Dialer and Bluetooth | Applied after sync |
| [ScoutDrop](airdrop/README.md) | `packages/apps/ScoutDrop` | Public app source. Packaging is optional and disabled by default |
| [Policy](https://github.com/halcyonproject/device_mediatek_sepolicy_vndr) and [ROM configuration](https://github.com/halcyonproject/vendor_halcyon) | `device/mediatek/sepolicy_vndr` and `vendor/halcyon` | Public Halcyon inputs |
| Private kernel package | `device/motorola/scout-kernel` | Matching boot, device trees and kernel modules |
| Private device vendor | `vendor/motorola/scout` | Motorola libraries, firmware and generated build definitions |

## Build with local inputs

After provisioning the [matching private inputs](docs/README.md#private-inputs) on your build host, run these commands in the same shell.

```bash
python3 "$HUB/tools/prepare_scout.py" "$SRC" --ready
bash "$HUB/tools/build_server/build.sh" "$SRC" check
bash "$HUB/tools/build_server/build.sh" "$SRC" ota
```

The default target is `halcyon_scout-cp2a-userdebug` with vanilla packages. The `check` action runs `m nothing`. See the [module build](docs/README.md#compile-the-feature-modules) to compile ScoutExtras and SystemUI separately. The `ota` action also runs `mka carthage`. Keep output and release credentials on your build host.

## Target and credits

The reference target is the Motorola Edge 60 Fusion `scout`, XT2503-2 RETIN, firmware `A171VCH.41-15`, MediaTek `mt6878`, ARM64, GKI 6.1 and Virtual A/B. Other variants require separate validation.

Thanks to the Halcyon Project, LineageOS, Motorola Scout maintainers and the patch authors named in each [patch header](patches/halcyon-17.0). New scripts use Apache-2.0. Adapted source retains its upstream licensing. No proprietary binaries or signing credentials are included.
