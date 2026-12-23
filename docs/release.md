# Release checklist

[Build guide](README.md) · [Hardware validation](validation.md) · [Installation status](../INSTALL-halcyon-17.0.md)

**This is a development build.** The current tree inherits development AVB keys and a hashtree migration flag. A successful local build or a passing ZIP check alone is insufficient to publish a release.

## Before a candidate

- [ ] Compile ScoutExtras, SystemUI, Settings and NestQuickStep with the matched pins. Complete the [feature test plan](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/SCOUT_EXTRAS.md) including owner isolation, notification privacy, game focus cleanup and charging behavior.
- [ ] Complete the [Liquid acceptance tests](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/LIQUID.md#device-acceptance) with effects off, lightweight and full. Check the optional graphics declaration, readability, frame times, doze, thermal fallback and battery use on each supported panel.
- [ ] Pin the hub commit and record the full resolved Android manifest. Check the six local patch results against the archive. A resolved manifest may name local commits unavailable on public remotes. Preserve the hub and the original sync manifest.
- [ ] Record authorized vendor and kernel revisions, firmware, feature flags, build variant, host tools and output directory in private build records.
- [ ] Resolve all build failures, partition limits, VINTF mismatches and SELinux issues. Validate the correct boot, DTBO, DLKM, recovery and panel inputs together.
- [ ] Replace test keys and qualify verified boot with hashtree protection enabled. Manage signing keys outside all public trees. Check both target-files and update signing with the intended production identity. See [Android release signing](https://source.android.com/docs/core/ota/sign_builds) and [AVB](https://source.android.com/docs/security/features/verifiedboot/avb).

## Inspect one full OTA

Pass an exact path to the archive from the current build. Example for the build directory in the [guide](README.md#build-options), with `OTA` set to the resulting absolute ZIP path.

```bash
python3 "$HUB/tools/preflash_check.py" "$OTA"
unzip -p "$OTA" META-INF/com/android/metadata
```

The offline checker expects an adjacent `.sha256sum` for that filename or an independently trusted digest passed with `--sha256`. It checks the archive SHA-256, ZIP CRCs, unique entries, Scout A/B metadata, the CrAU payload header and payload size and hash. Incremental, downgrade and wipe packages require separate review. It reads the archive without unpacking it. A matching sidecar confirms consistency only. Verify the signing identity, update compatibility and partition contents separately.

## Record the candidate

Keep the original source tree and build environment unchanged. Use a new directory on a private host, outside both checkouts.

```bash
bash "$HUB/tools/build_server/release.sh" "$SRC" "$OTA" "$HOME/scout-candidate-001"
```

This command checks local inputs and the archive, then records `resolved.xml`, `hub-revision.txt` and `ota.sha256sum`. It performs no signing, upload, flashing or publication. Confirm the archive belongs to that source build. Protect the record because it can include local repository names and paths.

## Before public distribution

- [ ] Complete the [hardware checklist](validation.md#hardware-checklist) on the exact target and candidate.
- [ ] Confirm the recovery route and backup restore. Validate fresh installation and each explicitly supported update path, with the tested signing identities and firmware documented.
- [ ] Publish only authorized artifacts. Keep proprietary input archives, keys, build logs, device identifiers and unsanitized diagnostics private.
- [ ] Prepare release notes with the exact filename, independent SHA-256, signing identity, variants, prerequisites, known issues, data-loss warnings and tested recovery instructions. Use a Halcyon-specific update channel.
- [ ] Update the [installation page](../INSTALL-halcyon-17.0.md) only after the procedure has been reproduced on hardware.
