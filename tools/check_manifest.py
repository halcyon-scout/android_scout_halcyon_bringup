#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the effective Halcyon manifest before downloading the public worktree."""
import argparse
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

from prepare_scout import REMOTES, plan


def validate(xml):
    doc = ET.fromstring(xml)
    remotes = {node.get("name"): node.get("fetch", "").rstrip("/") for node in doc.findall("remote")}
    public = {**REMOTES, "halcyon": "https://github.com/halcyonproject",
              "lineage": "https://github.com/LineageOS"}
    for remote, url in public.items():
        if remotes.get(remote) != url.rstrip("/"):
            raise ValueError(f"{remote}: expected remote URL {url}")
    paths = {}
    for node in doc.findall("project"):
        path = node.get("path", node.get("name"))
        if path in paths:
            raise ValueError(f"Duplicate checkout {path}")
        if path in ("vendor/motorola/scout", "device/motorola/scout-kernel"):
            raise ValueError(f"Keep private inputs outside the public sync: {path}")
        paths[path] = node
    for path, (_, attrs) in plan().items():
        if path not in paths:
            raise ValueError(f"Missing project {path}")
        default = "lineage" if path in ("hardware/lineage/interfaces", "hardware/google/pixel") else "halcyon"
        for key in ("name", "remote", "revision", "upstream"):
            expected = attrs.get(key, default)
            if paths[path].get(key) != expected:
                raise ValueError(f"{path}: expected {key}={expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path, help="Android source root after manifest installation")
    args = parser.parse_args()
    try:
        validate(subprocess.check_output(["repo", "manifest", "-o", "-"], cwd=args.tree))
    except (OSError, ValueError, KeyError, ET.ParseError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Scout manifest: {exc}")
    print("Resolved all 13 Scout pins and expected repository URLs")


if __name__ == "__main__":
    main()
