# Scout platform patches

[Build guide](README.md) · [Local manifest](../manifest/scout.xml) · [Patch archive](../patches/halcyon-17.0)

The [public LineageOS series](https://github.com/motorola-scout/android_scout_lineage_bringup/tree/8bcceeeb57d20e09dba957163dede9ac1d7223a4/patches/lineage-24.0) contributed 43 patch inputs. Nine combined diffs preserve the original patch names and credits in their headers. Each diff targets the base commit named in that header.

## Already present in Halcyon forks

These projects are forks of official Halcyon repositories. The manifest pins `frameworks/base` on `scout-extras-17.0` and keeps the media and MediaTek commits on `halcyon-17.0`. There are 50 affected files across the three forks. The 18 original framework inputs are joined by five SystemUI files for the [Scout Extras features](https://github.com/halcyon-scout/android_device_motorola_scout/blob/d0a6b98c9d0d2e889a71e330e3f3ac520dbecdd9/docs/SCOUT_EXTRAS.md). The patch directory name follows the underlying ROM version. Applying their diffs a second time would break the preparation flow.

| Path | Base → Scout | Inputs | Changes |
| --- | --- | ---: | --- |
| [frameworks/base](../patches/halcyon-17.0/frameworks_base.patch) | [1ec960b](https://github.com/halcyonproject/frameworks_base/commit/1ec960b6c8df473ecae3adcb8aa5938e467c4556) → [d84a32c](https://github.com/halcyon-scout/frameworks_base/commit/d84a32c821bf2b047f1fcb4adb82cbe8d7d83e8c) | 18 + Extras | Cutout alerts, double wave, ambient strip, optical UDFPS, panel illumination, wake gestures, AOD position, charging, anti-flicker, provider, audio, vibration and light handling |
| [frameworks/av](../patches/halcyon-17.0/frameworks_av.patch) | [5cdf1cd](https://github.com/halcyonproject/frameworks_av/commit/5cdf1cd7a8eae7761c870ad5316ffe9ee7eca72e) → [1290d87](https://github.com/halcyon-scout/frameworks_av/commit/1290d8779c9ba77ef8404dd1961ef1a7e1d0c190) | 11 | Dolby DAP, head pose, spatializer routing, USB audio and camera properties |
| [hardware/mediatek](../patches/halcyon-17.0/hardware_mediatek.patch) | [e39f198](https://github.com/halcyonproject/hardware_mediatek/commit/e39f198ab446b0efdc2ee513073e06ab757e3db4) → [1bd5c61](https://github.com/halcyon-scout/hardware_mediatek/commit/1bd5c6142ffed2b195f2733b9a2e6461eddbbef0) | 2 | Gadget cleanup and USB controller lookup |

## Applied on the build host

| Path | Inputs | Changes |
| --- | ---: | --- |
| [frameworks/native](../patches/halcyon-17.0/frameworks_native.patch) | 3 | Display modes, doze ordering and HDR metadata |
| [hardware/google/pixel](../patches/halcyon-17.0/hardware_google_pixel.patch) | 1 | USB controller selection at FunctionFS pull-up |
| [hardware/lineage/interfaces](../patches/halcyon-17.0/hardware_lineage_interfaces.patch) | 1 | Adaptive charging thresholds and readback |
| [hardware/motorola](../patches/halcyon-17.0/hardware_motorola.patch) | 1 | Torch rediscovery after a camera service change |
| [packages/apps/Dialer](../patches/halcyon-17.0/packages_apps_Dialer.patch) | 1 | Recorder cleanup when the service unbinds |
| [packages/modules/Bluetooth](../patches/halcyon-17.0/packages_modules_Bluetooth.patch) | 5 | HID retries, LHDCv5 configuration and speaker offload |

The hub checks the device revision and compares its XML and patch archive against the pinned device checkout. The [device helper](https://github.com/halcyon-scout/android_device_motorola_scout/blob/d0a6b98c9d0d2e889a71e330e3f3ac520dbecdd9/halcyon/prepare.py) verifies the three fork commits with reverse checks. It calculates the six remaining Git trees using temporary indexes. After preflight it leaves the patched projects on detached commits. Named branches remain intact. If a run stops after some switches, fix the reported cause and rerun `--apply`.

## Port decisions

The device uses Halcyon's common configuration, release token and OTA target. LiveDisplay and charging use the integrated framework implementation. The Lineage launcher, updater, ROM branding and bundled GApps selection do not belong in this product. The original app source for ScoutDrop is pinned directly. Its proprietary companions remain separate.

## Updating the series

1. Review the next official Halcyon revisions and changes in the base manifest. Keep any development work on named branches.
2. Rebase each affected diff in a disposable checkout. Preserve authorship and identify the exact base in the header. For a published fix, compare the resulting tree to the fork tree with `git rev-parse HEAD^{tree}`.
3. Update the device's `halcyon/scout.xml` and `halcyon/scout_forks.xml`, including each changed `base-rev`. Update the device's patch files and run its tests. Publish the public device commit before pinning it here.
4. In this hub, change the device revision, copy the reviewed diffs byte for byte and update the affected projects in `manifest/scout.xml`. A fork takes its remote, revision and upstream from the fork manifest. Keep the original project or extend-project tag.
5. Run the [validation steps](validation.md) in a fresh root. Verify the second preparation pass produces no new commits. Record the hub revision with every build.
