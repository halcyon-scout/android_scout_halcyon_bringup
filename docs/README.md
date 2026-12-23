# Build Halcyon with Scout Extras

Use branch `scout-extras-17.0` in this repository. The [manifest](../manifest/scout.xml) pins both the app and SystemUI to the same feature series. Media and MediaTek use the unchanged `halcyon-17.0` commits. The upstream Halcyon manifest stays on `17.0`. See the [feature guide](https://github.com/halcyon-scout/android_device_motorola_scout/blob/d0a6b98c9d0d2e889a71e330e3f3ac520dbecdd9/docs/SCOUT_EXTRAS.md) for runtime behavior and rollback.

[Home](../README.md) · [Patch guide](patches.md) · [Validation](validation.md) · [Release](release.md) · [Installation](../INSTALL-halcyon-17.0.md)

## Host and workspace

Use an x86-64 Linux Android build server. Budget at least 400 GB of free space and 64 GB of RAM, with extra space for additional output directories. Install the [Android build dependencies](https://source.android.com/docs/setup/start/requirements), Git and Git LFS, Repo, Bash, Python 3.10+, Make, a C++17 compiler, a JDK 17 or newer with Java source launch support, and GNU coreutils. Configure your Git identity on the server.

```bash
git lfs install
repo version
python3 --version
java -version
c++ --version
export HUB="$HOME/scout-extras-bringup"
export SRC="$HOME/android/halcyon-extras"
```

Clone the hub once as shown in the [quick start](../README.md#start-a-public-checkout). Use a fresh Android root. Keep an existing LineageOS tree or a manually cloned device tree separate. Choose the quick start **or** the manual commands below for the first sync.

## Manual first sync

```bash
(
  set -e
  mkdir -p "$SRC"
  cd "$SRC"
  repo init -u https://github.com/halcyonproject/manifest -b 17.0 --git-lfs
  python3 "$HUB/tools/prepare_scout.py" "$SRC" --install-manifest
  python3 "$HUB/tools/check_manifest.py" "$SRC"
  repo sync -c -j8
  python3 "$HUB/tools/prepare_scout.py" "$SRC" --apply
  python3 "$HUB/tools/check_scout_product.py" "$SRC"
  python3 "$HUB/tools/test_scout_ux.py" "$SRC"
)
```

The installer writes `.repo/local_manifests/scout.xml`. It refuses to overwrite a different file. This one manifest includes the device, so no separate device clone is needed. Halcyon supplies the `halcyon` and `lineage` remotes. The manifest adds five projects and extends eight existing ones, preserving upstream project settings. The remaining Android projects track the current Halcyon 17.0 manifest.

Expect three `Verified published` lines and six `Applied` lines on a fresh tree. The device helper checks all projects before switching any checkout. The hub also compares its patch files and manifest with the pinned device tree. The public checks require no private device inputs.

## Repeat runs

Run `python3 "$HUB/tools/prepare_scout.py" "$SRC"` to check the current revisions and patch results without changing checkouts. If the first download stopped, correct the reported cause and resume with `repo sync` from the source root. Before a later sync, save development changes on named branches and check `repo status`. Repo can move a project back to its manifest revision.

```bash
(
  set -e
  cd "$SRC"
  python3 "$HUB/tools/check_manifest.py" "$SRC"
  repo sync -c -j8
  python3 "$HUB/tools/prepare_scout.py" "$SRC" --apply
  python3 "$HUB/tools/prepare_scout.py" "$SRC"
)
```

If the hub pins change, review the manifest diff before moving to that release. A new root keeps the previous build reproducible. Never mix the two XML files from the standalone device guide with this combined manifest.

## Private inputs

Supply both directories locally on an authorized build host. Neither path is in the public manifest. These reference revisions come from the [public Lineage bring-up manifest](https://github.com/motorola-scout/android_scout_lineage_bringup/blob/8bcceeeb57d20e09dba957163dede9ac1d7223a4/manifest/scout.xml). Binary compatibility with Halcyon still needs validation.

| Path | Reference revision | Required inputs |
| --- | --- | --- |
| `device/motorola/scout-kernel` | `fee592725783e51d87832aefdd4dc6028b62cf01` | Paired kernel, boot.img, DTB files, dtbo.img, system_dlkm.img, vendor_dlkm.img and module directories for the ramdisk and recovery touch |
| `vendor/motorola/scout` | `bdd7b791621086b6548269ab722e94974b23e337` | Android.bp, BoardConfigVendor.mk, scout-vendor.mk, proprietary libraries, firmware, camera and audio modules |

Check the source revision or provenance of both packages and materialize LFS objects privately. Keep the boot images and modules from a matching set. The readiness check catches missing files, empty images and many unresolved pointers. It cannot establish version or hardware compatibility. The public `vendor/halcyon` project is the ROM configuration.

## Build options

| Variable | Default | Meaning |
| --- | --- | --- |
| `SCOUT_BUILD_VARIANT` | `userdebug` | Also accepts `user`. Both require independent signing review. |
| `WITH_GMS` | `false` | Use Halcyon's GMS package set when true. Requires `vendor/gms/config.mk`. |
| `SCOUT_SCOUTDROP` | `false` | Enable [ScoutDrop](../airdrop/README.md) only with its matching private components. |
| `SCOUT_CSOT_HDR` | `false` | Requires the matching CSOT panel and qualified HDR kernel module. |

Set options before the first build. Keep separate output directories for different variants, package sets and panel configurations.

```bash
export SCOUT_BUILD_VARIANT=userdebug WITH_GMS=false
export SCOUT_SCOUTDROP=false SCOUT_CSOT_HDR=false
export OUT_DIR="$SRC/out-scout-extras-vanilla-userdebug"
python3 "$HUB/tools/prepare_scout.py" "$SRC" --ready
bash "$HUB/tools/build_server/build.sh" "$SRC" check
bash "$HUB/tools/build_server/build.sh" "$SRC" ota
```

The device wrapper sources `build/envsetup.sh` and runs `lunch halcyon_scout-cp2a-userdebug` for this setup. It checks the selected product, release, variant and device before starting the graph check. The OTA goal is `mka carthage`. Inspect the new `halcyon_scout-*.zip` and its `.sha256sum` in `$OUT_DIR/target/product/scout`. If `OUT_DIR` was unset, use `$SRC/out/target/product/scout`. Continue with the [release checks](release.md).

## Compile the feature modules

To catch app or SystemUI errors before the full OTA, run the following after the `check` step and before `ota`. This example assumes the default userdebug variant and the exports above.

```bash
(
  cd "$SRC" || exit 1
  unset WITH_ADB_INSECURE
  source build/envsetup.sh || exit 1
  lunch halcyon_scout-cp2a-userdebug || exit 1
  m ScoutExtras SystemUI
)
```

Verify both modules build and check that the resulting product contains `ScoutExtras` under `system_ext/app`. The app relies on platform permissions. Run the [hardware checks](validation.md#hardware-checklist) on a matching test unit before considering a release.

## Failure guide

| Symptom | What to do |
| --- | --- |
| Duplicate project or unexpected remote | Check the main manifest URL, the 17.0 branch and the single local manifest. Inspect `repo manifest -o -`. |
| Wrong device or fork commit | Compare `git -C PATH rev-parse HEAD` with [scout.xml](../manifest/scout.xml). Save work before syncing the reported path. |
| Pending changes after sync | Run the hub helper with `--apply`, then run it without options. |
| Local edits or altered patch archive | Save edits, check `git status` and pair the same hub and device revisions. Avoid force-syncing a working tree. |
| Missing vendor module, tiny image or unknown Soong module | Check private inputs and Git LFS. Resolve missing dependencies and policy errors before building. |
| Invalid release, missing product or wrong SetupWizard | Check the device path, `cp2a` release and GMS flag. Remove any separate Lineage GApps selection from the build plan. |
| Missing Scout Extras controls | Check `device/motorola/scout/extras/Android.bp` and the `frameworks/base` pin. Rebuild ScoutExtras and SystemUI together. The launcher entry is available even if Settings does not surface the tile. |
| No ZIP after `check` | The graph check stops before compilation. Run `ota` and inspect the first failing command. |
