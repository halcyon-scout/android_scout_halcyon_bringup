# ScoutDrop on Halcyon

[Build options](../docs/README.md#build-options) · [App source at the pinned revision](https://github.com/motorola-scout/android_packages_apps_ScoutDrop/tree/914794b0990ef8b2155c5415c6a567583b2a0193)

The manifest syncs the public app under `packages/apps/ScoutDrop`. Keeping the source available lets the device helper verify the same public inputs for every build. The default product uses `SCOUT_SCOUTDROP=false`.

To qualify the optional feature, obtain the matching private daemons, WLAN image and `SHA256SUMS` under `vendor/motorola/scout/scoutdrop` on your build host. Verify the source and revision of the package first. The feature flag selects the app, init configuration, filesystem IDs, policy and alternate `vendor_dlkm.img` together.

```bash
export SCOUT_SCOUTDROP=true
export OUT_DIR="$SRC/out-scout-drop"
python3 "$HUB/tools/prepare_scout.py" "$SRC" --ready
bash "$HUB/tools/build_server/build.sh" "$SRC" check
```

Stop on a missing module, checksum failure or policy error. Test normal Wi-Fi, hotspot, Bluetooth coexistence, idle drain, discovery permissions and transfers between your own devices. Record results separately from the default build. To return to the baseline, set the flag to `false` and switch back to the original output directory. No private package is stored here.
