#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Run public source checks without requiring a vendor tree or a connected phone."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent


def check(tree):
    device = tree / "device/motorola/scout"
    subprocess.run([sys.executable, "-B", TOOLS / "prepare_scout.py", tree], cwd=tree, check=True)
    subprocess.run([sys.executable, "-B", device / "halcyon/tests/test_port.py"], cwd=tree, check=True)
    subprocess.run([sys.executable, "-B", device / "halcyon/tests/test_extras.py"], cwd=tree, check=True)
    subprocess.run([sys.executable, "-B", device / "halcyon/tests/test_liquid.py"], cwd=tree, check=True)
    common = tree / "vendor/halcyon"
    for rel in ("config/common.mk", "config/BoardConfigReservedSize.mk", "build/tasks/carthage.mk"):
        if not (common / rel).is_file():
            raise ValueError(f"Missing vendor/halcyon/{rel}")
    release = (common / "vars/aosp_target_release").read_text()
    if not re.search(r"^aosp_target_release=cp2a\s*$", release, re.M):
        raise ValueError("Expected Halcyon release cp2a")
    print("Public product checks passed for halcyon_scout-cp2a-userdebug")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    args = parser.parse_args()
    try:
        check(args.tree.expanduser().resolve())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Scout product: {exc}")
