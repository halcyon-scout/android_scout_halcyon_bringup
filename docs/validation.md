# Validation record

[Build guide](README.md) · [Release gates](release.md) · [Device port notes](https://github.com/halcyon-scout/android_device_motorola_scout/blob/a1b722dbbaff6fd6c24a63ced914110aca9c8fbe/docs/PORTING.md)

## What has been checked

| Check | Evidence and limits |
| --- | --- |
| Manifest resolution | The upstream [Repo parser](https://github.com/GerritCodeReview/git-repo/tree/c3060840ef53b2eedffe54efaf1861e83e62bea0) loaded [Halcyon 17.0](https://github.com/halcyonproject/manifest/tree/bd66d6222ad1c1951e05b763e3d8b0d76bbf69be), its four XML includes and the combined local manifest. All 13 pins resolved among 1,236 projects in that snapshot. GitHub returned each pinned commit. |
| Device and archive | Device `a1b722d` has tree `875f0311d66943f47c27e3ab2884529f88005b46`. The hub matched the two embedded manifests and all nine patch files. |
| Published forks | The three complete Git trees matched the expected changes across 45 files. The original official 17.0 branches remain the bases. |
| Local preparation | Reduced Git checkouts with fixture commit IDs exercised real Git patch application. Three already patched forks were recognized, six detached commits were created and the second pass left all nine unchanged. Altered patches and a dirty device checkout were rejected. |
| Host tests | Nine hub tests covered manifest resolution, safe installation, patch structure, argument handling, a simulated ADB report and synthetic OTA failures. Eight device tests covered product configuration, firmware inputs, patch preflight and a compiled charging test. |
| Source behavior | Java and C++ host harnesses exercised recorder cleanup, camera provider scope, light enumeration and mapper metadata capability on the changed source snippets. |
| Build routing | The sync driver was exercised with simulated network operations. With fixture inputs and simulated Android build commands, both `user` and `userdebug` selected the expected `check` and `ota` goals. Removing the stand-in vendor tree blocked readiness. |
| Pending | Full network sync, real proprietary packages, Android graph and compile, policy, VINTF, OTA signing, install, hardware and update validation. |

## Run again

The hub tests work without an Android checkout. The last three commands need the prepared public tree.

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

- [ ] Confirm Android 17, Halcyon 17.0, Scout identity, slot, SELinux enforcing, boot completion, recovery touch, data encryption and repeated cold boots.
- [ ] Test fingerprint enrollment and unlocking with screen on, off and AOD. Check panel illumination, proximity, brightness, refresh-rate transitions and thermal behavior.
- [ ] Test SIM detection, ordinary voice calls, SMS, mobile data, IMS registration and handover with supported carriers.
- [ ] Test front and rear cameras, recording, gallery handoff and the torch gesture after camera use.
- [ ] Test speakers, earpiece, microphones, USB audio, Bluetooth calls, media routing, HID reconnects and spatial audio.
- [ ] Check Wi-Fi, hotspot, NFC, GNSS, USB transfer, ADB reconnect and suspend drain.
- [ ] Check charging temperature, charge-limit reset and threshold readback. Validate optional features separately.
- [ ] Validate the upgrade path, slot switch, data retention, failed-update recovery and return to stock in a controlled lab.

Keep raw logs and identifiers private. Share a minimal redacted failure report with the first failing step, expected behavior and reproduction steps.
