#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Install the public Scout manifest or check and prepare its pinned Halcyon sources."""

import argparse
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HUB = Path(__file__).resolve().parents[1]
MANIFEST = HUB / "manifest/scout.xml"
PATCHES = HUB / "patches/halcyon-17.0"
DEVICE = "device/motorola/scout"
LIQUID = {"frameworks/base", "packages/apps/Nest", "packages/apps/Settings", "vendor/halcyon"}
FORKS = {"hardware/mediatek", "frameworks/av"} | LIQUID
REMOTES = {"scout-platform": "https://github.com/halcyon-scout/",
           "scout-apps": "https://github.com/motorola-scout/"}
LOCAL = Path(".repo/local_manifests/scout.xml")


def git(path, *args):
    result = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{path}: git {args[0]} failed. {result.stderr.strip()}")
    return result.stdout.strip()


def read_manifest(file):
    root = ET.parse(file).getroot()
    projects, remotes = {}, {}
    if root.tag != "manifest":
        raise ValueError(f"{file}: expected Repo manifest")
    for node in root:
        if node.tag == "remote":
            name = node.attrib["name"]
            if name in remotes or set(node.attrib) != {"name", "fetch"} or len(node):
                raise ValueError(f"{file}: unexpected remote {name}")
            remotes[name] = node.attrib["fetch"]
            continue
        path = node.get("path", "")
        if (node.tag not in ("project", "extend-project") or len(node)
                or path in projects or not re.fullmatch(r"[\w-]+(?:/[\w-]+)+", path)
                or not re.fullmatch(r"[0-9a-f]{40}", node.get("revision", ""))
                or not re.fullmatch(r"[\w-]+", node.get("name", ""))
                or not node.get("upstream", "").startswith("refs/heads/")
                or path.startswith("vendor/motorola/")
                or (path.startswith("device/motorola/") and path != DEVICE)):
            raise ValueError(f"{file}: invalid or duplicate entry {path}")
        projects[path] = (node.tag, dict(node.attrib))
    return projects, remotes


def plan():
    projects, remotes = read_manifest(MANIFEST)
    if remotes != REMOTES or len(projects) != 15 or not (FORKS | {DEVICE}) <= projects.keys():
        raise ValueError("Expected the public Scout manifest with 15 pins")
    for path, (tag, attrs) in projects.items():
        if set(attrs) - {"name", "path", "remote", "revision", "upstream"}:
            raise ValueError(f"{path}: unexpected manifest attribute")
        if path in FORKS | {DEVICE}:
            wanted = "scout-extras-17.0" if path in LIQUID | {DEVICE} else "halcyon-17.0"
            if attrs.get("remote") != "scout-platform" or attrs["upstream"] != f"refs/heads/{wanted}":
                raise ValueError(f"{path}: expected a published Scout project")
        elif attrs.get("remote") not in (None, "scout-apps", "halcyon"):
            raise ValueError(f"{path}: unexpected remote")
    tag, attrs = projects[DEVICE]
    if tag != "project" or attrs["name"] != "android_device_motorola_scout":
        raise ValueError("Unexpected device repository")
    return projects


def install(root):
    plan()
    dest = root / LOCAL
    if not (root / ".repo/manifest.xml").is_file():
        raise ValueError("Initialize halcyonproject/manifest branch 17.0 first")
    origin = git(root / ".repo/manifests", "config", "--get", "remote.origin.url")
    if origin.rstrip("/").removesuffix(".git") != "https://github.com/halcyonproject/manifest":
        raise ValueError("Expected a Halcyon manifest checkout initialized by server_fetch_all.sh")
    if dest.parent.is_symlink() or dest.is_symlink():
        raise ValueError(f"{dest}: unexpected symlink")
    dest.parent.mkdir(exist_ok=True)
    if any(other != dest for other in dest.parent.glob("*.xml")):
        raise ValueError("Use a fresh root without other local manifests, including scout_forks.xml")
    content = MANIFEST.read_bytes()
    if dest.exists():
        if dest.read_bytes() != content:
            raise ValueError(f"Refusing to overwrite a different {dest}")
        print(f"Already installed {dest}")
        return
    if (root / DEVICE).exists():
        raise ValueError("Manual Scout checkout detected. Set up the hub in a fresh root")
    with dest.open("xb") as output:
        output.write(content)
    print(f"Installed {dest}")


def verify_device(root):
    projects = plan()
    device = root / DEVICE
    actual = root / LOCAL
    if not actual.is_file() or actual.read_bytes() != MANIFEST.read_bytes():
        raise ValueError("Missing or different installed scout.xml. See the hub setup guide")
    if (actual.parent / "scout_forks.xml").exists():
        raise ValueError("This hub combines both device manifests. Remove the duplicate in a fresh setup")
    if not (device / ".git").exists():
        raise ValueError(f"Missing {device}. Sync the hub manifest first")
    revision = projects[DEVICE][1]["revision"]
    if git(device, "rev-parse", "HEAD") != revision:
        raise ValueError(f"{DEVICE}: expected {revision}. Sync the pinned device tree")
    if git(device, "status", "--porcelain", "--untracked-files=normal"):
        raise ValueError(f"{DEVICE}: save any local changes before proceeding")

    port = device / "halcyon"
    upstream, apps = read_manifest(port / "scout.xml")
    forks, platform = read_manifest(port / "scout_forks.xml")
    if (apps | platform != REMOTES or set(forks) != FORKS or set(upstream) != set(projects) - {DEVICE}):
        raise ValueError("Public project lists disagree with the device checkout")
    for path, (tag, attrs) in upstream.items():
        if path in forks:
            ext, change = forks[path]
            if (ext != "extend-project" or change.pop("base-rev") != attrs["revision"]
                    or change["name"] != attrs["name"]):
                raise ValueError(f"{path}: wrong fork base or project")
            attrs.update(change)
        if (tag, attrs) != projects[path]:
            raise ValueError(f"{path}: hub pin differs from the device manifest")
    expected = {f.name for f in (port / "patches").glob("*.patch")}
    if len(expected) != 12 or expected != {f.name for f in PATCHES.glob("*.patch")}:
        raise ValueError("Expected twelve matching device and hub patch files")
    for name in sorted(expected):
        if (PATCHES / name).read_bytes() != (port / "patches" / name).read_bytes():
            raise ValueError(f"Patch archive differs from device checkout: {name}")
    print(f"Verified Scout device {revision[:12]}, manifest and 12 patch files", flush=True)
    return port


def prepare(root, mode=None):
    port = verify_device(root)
    pins = plan()
    for path in sorted(FORKS):
        if git(root / path, "rev-parse", "HEAD") != pins[path][1]["revision"]:
            raise ValueError(f"{path}: expected the published fork. Check the manifest and sync")
    command = [sys.executable, "-B", str(port / "prepare.py")]
    if mode:
        command.append(mode)
    subprocess.run(command, cwd=root, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path, help="Android source root")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--install-manifest", action="store_true", help="install before repo sync")
    modes.add_argument("--apply", action="store_true", help="preflight and apply remaining patches")
    modes.add_argument("--ready", action="store_true", help="also check local build inputs")
    args = parser.parse_args()
    root = args.tree.expanduser().resolve()
    try:
        if args.install_manifest:
            install(root)
        else:
            prepare(root, "--apply" if args.apply else "--ready" if args.ready else None)
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    except (OSError, KeyError, ValueError, ET.ParseError) as exc:
        sys.exit(f"Scout: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
