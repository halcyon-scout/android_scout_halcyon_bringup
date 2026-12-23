# Scout platform patches

[Build guide](README.md) · [Local manifest](../manifest/scout.xml) · [Patch archive](../patches/halcyon-17.0)

The [public LineageOS series](https://github.com/motorola-scout/android_scout_lineage_bringup/tree/8bcceeeb57d20e09dba957163dede9ac1d7223a4/patches/lineage-24.0) contributed 43 patch inputs. Nine combined diffs preserve the original patch names and credits in their headers. The framework diff also includes Scout Extras and Liquid. Three more diffs cover the launcher, Settings and shared renderer, making twelve in total. Each diff targets the base commit named in that header.

## Already present in Halcyon forks

The six forks come from official Halcyon projects and cover 65 changed paths. The manifest selects `scout-extras-17.0` for the framework, Nest, Settings and Halcyon vendor. Media and MediaTek keep their `halcyon-17.0` revisions. The [Scout Extras](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/SCOUT_EXTRAS.md) and [Liquid](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/LIQUID.md) guides explain the new features. The archive directory name follows the underlying ROM version. Skip manual application on a published fork.

| Path | Base → Scout | Inputs | Changes |
| --- | --- | ---: | --- |
| [frameworks/base](../patches/halcyon-17.0/frameworks_base.patch) | [1ec960b](https://github.com/halcyonproject/frameworks_base/commit/1ec960b6c8df473ecae3adcb8aa5938e467c4556) → [a4f9ba3](https://github.com/halcyon-scout/frameworks_base/commit/a4f9ba314e3be25b7673a1ca425c4c5f6863639c) | 18 + Extras and Liquid | Glass surfaces and regional blur, cutout alerts, double wave, ambient strip, optical UDFPS, panel illumination, wake gestures, AOD position, charging, anti-flicker, provider, audio, vibration and light handling |
| [frameworks/av](../patches/halcyon-17.0/frameworks_av.patch) | [5cdf1cd](https://github.com/halcyonproject/frameworks_av/commit/5cdf1cd7a8eae7761c870ad5316ffe9ee7eca72e) → [1290d87](https://github.com/halcyon-scout/frameworks_av/commit/1290d8779c9ba77ef8404dd1961ef1a7e1d0c190) | 11 | Dolby DAP, head pose, spatializer routing, USB audio and camera properties |
| [hardware/mediatek](../patches/halcyon-17.0/hardware_mediatek.patch) | [e39f198](https://github.com/halcyonproject/hardware_mediatek/commit/e39f198ab446b0efdc2ee513073e06ab757e3db4) → [1bd5c61](https://github.com/halcyon-scout/hardware_mediatek/commit/1bd5c6142ffed2b195f2733b9a2e6461eddbbef0) | 2 | Gadget cleanup and USB controller lookup |
| [packages/apps/Nest](../patches/halcyon-17.0/packages_apps_Nest.patch) | [e19c5dc](https://github.com/halcyonproject/packages_apps_Nest/commit/e19c5dcefcecfc55f46e6c8f534f84cb2fba5a14) → [8915c67](https://github.com/halcyon-scout/packages_apps_Nest/commit/8915c670d18141c44da15c0ea6fff8a63151d053) | Liquid | Glass behind eligible dock icons and inside folders |
| [packages/apps/Settings](../patches/halcyon-17.0/packages_apps_Settings.patch) | [b680e2e](https://github.com/halcyonproject/packages_apps_Settings/commit/b680e2e4b3af18db6b54f5249fdd0d51ac4a9153) → [f24be77](https://github.com/halcyon-scout/packages_apps_Settings/commit/f24be77ed329a4920d69566217b59dfe213ceb19) | Liquid | Outlines for titled homepage cards |
| [vendor/halcyon](../patches/halcyon-17.0/vendor_halcyon.patch) | [244e6e0](https://github.com/halcyonproject/vendor_halcyon/commit/244e6e0b984172069feb6cab225d58b0d383198d) → [b96439c](https://github.com/halcyon-scout/vendor_halcyon/commit/b96439cb218016cb0c3b61bb9d214e2cc181640e) | Liquid | Shared Liquid renderer, appearance policy and Soong filegroup |

## Applied on the build host

| Path | Inputs | Changes |
| --- | ---: | --- |
| [frameworks/native](../patches/halcyon-17.0/frameworks_native.patch) | 3 | Display modes, doze ordering and HDR metadata |
| [hardware/google/pixel](../patches/halcyon-17.0/hardware_google_pixel.patch) | 1 | USB controller selection at FunctionFS pull-up |
| [hardware/lineage/interfaces](../patches/halcyon-17.0/hardware_lineage_interfaces.patch) | 1 | Adaptive charging thresholds and readback |
| [hardware/motorola](../patches/halcyon-17.0/hardware_motorola.patch) | 1 | Torch rediscovery after a camera service change |
| [packages/apps/Dialer](../patches/halcyon-17.0/packages_apps_Dialer.patch) | 1 | Recorder cleanup when the service unbinds |
| [packages/modules/Bluetooth](../patches/halcyon-17.0/packages_modules_Bluetooth.patch) | 5 | HID retries, LHDCv5 configuration and speaker offload |

The hub checks the device revision and compares its XML and patch archive against the pinned device checkout. The [device helper](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/halcyon/prepare.py) verifies the six fork commits with reverse checks. It calculates the six remaining Git trees using temporary indexes. After preflight it leaves the patched projects on detached commits. Named branches remain intact. If a run stops after some switches, fix the reported cause and rerun `--apply`.

## Port decisions

The device uses Halcyon's common configuration, release token and OTA target. LiveDisplay and charging use the integrated framework implementation. The Lineage launcher, updater, ROM branding and bundled GApps selection do not belong in this product. The original app source for ScoutDrop is pinned directly. Its proprietary companions remain separate.

## Updating the series

1. Review the next official Halcyon revisions and changes in the base manifest. Keep any development work on named branches.
2. Rebase each affected diff in a disposable checkout. Preserve authorship and identify the exact base in the header. For a published fix, compare the resulting tree to the fork tree with `git rev-parse HEAD^{tree}`.
3. Update the device's `halcyon/scout.xml` and `halcyon/scout_forks.xml`, including each changed `base-rev`. Update the device's patch files and run its tests. Publish the public device commit before pinning it here.
4. In this hub, change the device revision, copy the reviewed diffs byte for byte and update the affected projects in `manifest/scout.xml`. A fork takes its remote, revision and upstream from the fork manifest. Keep the original project or extend-project tag.
5. Run the [validation steps](validation.md) in a fresh root. Verify the second preparation pass produces no new commits. Record the hub revision with every build.
