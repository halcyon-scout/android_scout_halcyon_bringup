# Validation record

[Build guide](README.md) · [Release gates](release.md) · [Device port notes](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/PORTING.md)

## Scout Extras and Halcyon Liquid source checks

These results cover the `scout-extras-17.0` branch on the manifest snapshot below. No Android image or APK was built.

| Check | Result and scope |
| --- | --- |
| Feature pairing | The GitHub device commit [6484616](https://github.com/halcyon-scout/android_device_motorola_scout/commit/6484616ecae8776b553e03152bde56fcc1acd662) has tree `3ef8365c7506b819e0e7c9b924359a456e86f95c`. Its two embedded manifests and twelve patch files matched the combined bring-up manifest and archive. |
| SystemUI | The framework commit [a4f9ba3](https://github.com/halcyon-scout/frameworks_base/commit/a4f9ba314e3be25b7673a1ca425c4c5f6863639c) matched the expected complete Git tree `ebd4ecc7aa35de405e995e7e92b28c60a1683bd1`. The combined patch applied on the 40 affected paths and passed a reverse check. |
| Host tests | All 24 tests passed across 10 hub, 8 device, 3 Scout Extras and 3 Liquid tests. The hub rejects a mismatched feature branch. Java assertions cover the actual alert and wave policy, temperature parsing, charging windows, history limits and game suggestions. |
| Android source review | Ten Java source files passed a host compile against partial Android API stubs. Kotlin, the shader and device graphics remain uncompiled here. Only a platform build can check all hidden APIs, original SystemUI classes, resources, signing and Soong dependencies. |
| Liquid | The Java policy tests cover the master switch, all eight areas, presets, owner, doze, thermal and Battery Saver behavior, opacity floors and blur limits. The public tests exercise the product rule with substitute profiles. |
| Profile checks | A separate Make fixture used the private profile rules with synthetic files. The complete set enabled the declaration. Each of 18 individual missing files or an incomplete module list removed it. These checks cannot establish graphics compatibility or performance. |
| Device testing | The [Scout Extras test plan](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/SCOUT_EXTRAS.md), [Liquid acceptance tests](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/LIQUID.md#device-acceptance) and hardware checklist below are open. |

## Bring-up checks

| Check | Evidence and limits |
| --- | --- |
| Manifest resolution | The upstream [Repo parser](https://github.com/GerritCodeReview/git-repo/tree/c3060840ef53b2eedffe54efaf1861e83e62bea0) loaded [Halcyon 17.0](https://github.com/halcyonproject/manifest/tree/bd66d6222ad1c1951e05b763e3d8b0d76bbf69be), its four XML includes and the combined local manifest. All 15 pins resolved among 1,236 projects in that snapshot. GitHub returned each pinned commit. |
| Published forks | The six forks cover 65 paths. The four Liquid diffs replayed and reversed on the affected sources. The full published Git trees for the framework, Nest, Settings and Halcyon vendor matched the expected trees. The official Halcyon 17.0 commits remain the patch bases. |
| Local preparation | Reduced Git checkouts with fixture commit IDs exercised real Git patch application. Six already patched forks were recognized, six detached commits were created and the second pass left all twelve unchanged. The standalone path applied all twelve locally and reproduced the same Git trees. Its second pass also made no changes. Altered patches and a dirty device checkout were rejected. |
| Host tests | The suites cover manifest resolution, safe installation, patch structure, argument handling, a simulated ADB report, synthetic OTA failures, product configuration, firmware inputs, patch preflight and a compiled charging test. |
| Source behavior | Java and C++ host harnesses exercised recorder cleanup, camera provider scope, light enumeration and mapper metadata capability on the changed source snippets. |
| Build routing | The sync driver was exercised with simulated network operations. With fixture inputs and simulated Android build commands, both `user` and `userdebug` selected the expected `check` and `ota` goals. Removing the stand-in vendor tree blocked readiness. |
| Pending | Full network sync, real proprietary packages, Android graph and compile, policy, VINTF, OTA signing, install, hardware and update validation. |

## Run again

The hub tests work without an Android checkout. The last three commands need the prepared public tree. The product checker runs `test_port.py`, `test_extras.py` and `test_liquid.py` from the pinned device checkout.

```bash
python3 -B -m unittest discover -s "$HUB/tools/tests" -v
python3 "$HUB/tools/check_manifest.py" "$SRC"
python3 "$HUB/tools/check_scout_product.py" "$SRC"
python3 "$HUB/tools/test_scout_ux.py" "$SRC"
```

After the first successful preparation, use the following check to detect a second run that unexpectedly moves a project. Keep the files private if a local checkout includes any additional manifests.

```bash
(
  set -e
  cd "$SRC"
  records=$(mktemp -d)
  repo manifest -r -o "$records/before.xml"
  python3 "$HUB/tools/prepare_scout.py" "$SRC" --apply
  repo manifest -r -o "$records/after.xml"
  diff -u "$records/before.xml" "$records/after.xml"
)
```

## Hardware checklist

All items below await validation on a matching spare device. Record the firmware, SKU, panel, build ID, options and pass or failure for each run. After an authorized test installation and normal boot, run `bash "$HUB/tools/device_status.sh"` with one ADB device connected, or add its serial as the final argument. The script reads selected system properties and SELinux status. It performs no installation or settings changes.

- [ ] Check all eight [Liquid areas](https://github.com/halcyon-scout/android_device_motorola_scout/blob/6484616ecae8776b553e03152bde56fcc1acd662/docs/LIQUID.md#where-it-appears), reflection settings, window blur support, owner switching, lightweight mode and reset. Compare frame times and power use on the same device.
- [ ] Verify the launcher and Settings entry, dashboard readings, privacy controls, cutout alerts, double wave, charging modes, game profiles and the secondary AOD clock with music and weather. Repeat with features off.
- [ ] Confirm Android 17, Halcyon 17.0, Scout identity, slot, SELinux enforcing, boot completion, recovery touch, data encryption and repeated cold boots.
- [ ] Test fingerprint enrollment and unlocking with screen on, off and AOD. Check panel illumination, proximity, brightness, refresh-rate transitions and thermal behavior.
- [ ] Test SIM detection, ordinary voice calls, SMS, mobile data, IMS registration and handover with supported carriers.
- [ ] Test front and rear cameras, recording, gallery handoff and the torch gesture after camera use.
- [ ] Test speakers, earpiece, microphones, USB audio, Bluetooth calls, media routing, HID reconnects and spatial audio.
- [ ] Check Wi-Fi, hotspot, NFC, GNSS, USB transfer, ADB reconnect and suspend drain.
- [ ] Check charging temperature, charge-limit reset and threshold readback. Validate optional features separately.
- [ ] Validate the upgrade path, slot switch, data retention, failed-update recovery and return to stock in a controlled lab.

Keep raw logs and identifiers private. Share a minimal redacted failure report with the first failing step, expected behavior and reproduction steps.
