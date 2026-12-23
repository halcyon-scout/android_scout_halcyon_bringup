# Halcyon 17.0 with Scout Extras

**Motorola Edge 60 Fusion · scout · Android 17 · Unofficial**

[Build guide](docs/README.md) · [Source manifest](manifest/scout.xml) · [Patches](docs/patches.md) · [Test results](docs/validation.md) · [Release checklist](docs/release.md) · [Installation status](INSTALL-halcyon-17.0.md)

This repository brings the public Scout device tree, platform fixes and build checks together for Halcyon. It follows the layout of the [Scout LineageOS bring-up](https://github.com/motorola-scout/android_scout_lineage_bringup/tree/8bcceeeb57d20e09dba957163dede9ac1d7223a4). The **`scout-extras-17.0`** branch pairs Scout Extras with SystemUI, Nest, Settings and the shared Halcyon Liquid renderer. The [baseline bring-up](https://github.com/halcyon-scout/android_scout_halcyon_bringup/tree/halcyon-17.0) remains on `halcyon-17.0`.

**[Halcyon Liquid](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/LIQUID.md)** adds an optional glass finish for Quick Settings, notifications, volume, the lock screen clock, power menu, cutout alerts, Nest and Settings. It starts off. After a successful build and boot, open **Scout Extras → Halcyon Liquid → Use Halcyon Liquid**. The panel includes per-area switches, tints, opacity, blur and a lightweight option.

Open the [Scout Extras guide](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/SCOUT_EXTRAS.md) for controls, permissions and on-device tests. The panel shows battery and thermal readings. It includes cutout alerts, smart charging, Game Space with optional offline suggestions, double-wave shortcuts, recent access to the camera, microphone and clipboard and a secondary always-on clock with optional weather and music.

> **Development status**
>
> Offline tests and patch checks pass. Full Android compilation, signing, installation and hardware testing are pending. This repository has no flashable release. The private Motorola vendor and kernel packages stay outside the public sync.

## Start a public checkout

Use a Linux Android build host with Git, Git LFS, Repo, Python 3.10+, Make, a JDK 17+ and a C++17 compiler. Keep this hub outside the Android checkout. The first sync requires an empty or new directory and downloads the Halcyon source tree.

```bash
export HUB="$HOME/scout-extras-bringup"
export SRC="$HOME/android/halcyon-extras"
git clone --single-branch --branch scout-extras-17.0 https://github.com/halcyon-scout/android_scout_halcyon_bringup.git "$HUB"
python3 -B -m unittest discover -s "$HUB/tools/tests" -v
JOBS=8 bash "$HUB/tools/server_fetch_all.sh" "$SRC"
python3 "$HUB/tools/check_scout_product.py" "$SRC"
python3 "$HUB/tools/test_scout_ux.py" "$SRC"
```

The first command after cloning runs the hub tests offline. The sync script initializes [Halcyon 17.0](https://github.com/halcyonproject/manifest/tree/17.0), installs **one** local manifest and validates all 15 Scout pins. It checks six prepared forks and applies the remaining six patches as local detached commits. A second preparation run verifies the result. Keep the standalone device manifests out of this workspace.

## Project map

| Source | Android path | Role |
| --- | --- | --- |
| [Device tree](https://github.com/halcyon-scout/android_device_motorola_scout/tree/6484616ecae8776b553e03152bde56fcc1acd662) | `device/motorola/scout` | Scout Extras app, product, board, overlays, SELinux, VINTF and preparation tools |
| [Framework](https://github.com/halcyon-scout/frameworks_base/tree/a4f9ba314e3be25b7673a1ca425c4c5f6863639c) | `frameworks/base` | Liquid surfaces, SystemUI alerts, gestures, ambient clock, fingerprint, panel, charging, audio and lights |
| [Media](https://github.com/halcyon-scout/frameworks_av/tree/1290d8779c9ba77ef8404dd1961ef1a7e1d0c190) | `frameworks/av` | Dolby, audio routing, spatializer and camera |
| [MediaTek](https://github.com/halcyon-scout/hardware_mediatek/tree/1bd5c6142ffed2b195f2733b9a2e6461eddbbef0) | `hardware/mediatek` | USB gadget teardown and controller selection |
| [Nest](https://github.com/halcyon-scout/packages_apps_Nest/tree/8915c670d18141c44da15c0ea6fff8a63151d053) | `packages/apps/Nest` | Glass behind eligible dock icons and inside folders |
| [Settings](https://github.com/halcyon-scout/packages_apps_Settings/tree/f24be77ed329a4920d69566217b59dfe213ceb19) | `packages/apps/Settings` | Outlines for titled homepage cards |
| [Halcyon configuration](https://github.com/halcyon-scout/vendor_halcyon/tree/b96439cb218016cb0c3b61bb9d214e2cc181640e) | `vendor/halcyon` | Shared Liquid renderer, appearance policy and Soong filegroup |
| [Six local changes](docs/patches.md) | Native framework, three hardware projects, Dialer and Bluetooth | Applied after sync |
| [ScoutDrop](airdrop/README.md) | `packages/apps/ScoutDrop` | Public app source. Packaging is optional and disabled by default |
| [Policy](https://github.com/halcyonproject/device_mediatek_sepolicy_vndr) | `device/mediatek/sepolicy_vndr` | MediaTek vendor policy |
| Private kernel package | `device/motorola/scout-kernel` | Matching boot, device trees and kernel modules |
| Private device vendor | `vendor/motorola/scout` | Motorola libraries, firmware and generated build definitions |

## Build with local inputs

After provisioning the [matching private inputs](docs/README.md#private-inputs) on your build host, run these commands in the same shell.

```bash
python3 "$HUB/tools/prepare_scout.py" "$SRC" --ready
bash "$HUB/tools/build_server/build.sh" "$SRC" check
bash "$HUB/tools/build_server/build.sh" "$SRC" ota
```

The default target is `halcyon_scout-cp2a-userdebug` with vanilla packages. The `check` action runs `m nothing`. See the [module build](docs/README.md#compile-the-feature-modules) to compile ScoutExtras, SystemUI, Settings and Nest separately. The `ota` action also runs `mka carthage`. Keep output and release credentials on your build host.

## Target and credits

The reference target is the Motorola Edge 60 Fusion `scout`, XT2503-2 RETIN, firmware `A171VCH.41-15`, MediaTek `mt6878`, ARM64, GKI 6.1 and Virtual A/B. Other variants require separate validation.

Thanks to the Halcyon Project, LineageOS, Motorola Scout maintainers and the patch authors named in each [patch header](patches/halcyon-17.0). New scripts use Apache-2.0. Adapted source retains its upstream licensing. No proprietary binaries or signing credentials are included.
