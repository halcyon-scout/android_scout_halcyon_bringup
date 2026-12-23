# SPDX-License-Identifier: Apache-2.0
"""Offline tests. No Android source sync, private files or connected device required."""
import base64
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import check_manifest
import preflash_check as ota
import prepare_scout as scout


class Hub(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_public_plan(self):
        projects = scout.plan()
        self.assertEqual(sum(tag == "project" for tag, _ in projects.values()), 5)
        self.assertEqual({p for p, (_, a) in projects.items() if a.get("remote") == "scout-platform"},
                         scout.FORKS | {scout.DEVICE})
        self.assertEqual(len(list(scout.PATCHES.glob("*.patch"))), 12)
        patches = {p for p in projects if (scout.PATCHES / (p.replace("/", "_") + ".patch")).is_file()}
        self.assertTrue(scout.FORKS <= patches)
        self.assertEqual(len(patches - scout.FORKS), 6)
        for path in patches:
            patch = scout.PATCHES / (path.replace("/", "_") + ".patch")
            diff = subprocess.check_output(["git", "apply", "--numstat", patch], cwd=self.root)
            self.assertTrue(diff.strip())
            if path not in scout.FORKS:
                self.assertIn(projects[path][1]["revision"], patch.read_text().splitlines()[2])

    def test_extras_pair(self):
        for path in sorted(scout.FORKS | {scout.DEVICE}):
            with self.subTest(path=path):
                doc = ET.parse(scout.MANIFEST)
                item = doc.find(f"./*[@path='{path}']")
                feature = path in (scout.DEVICE, "frameworks/base", "packages/apps/Nest",
                                   "packages/apps/Settings", "vendor/halcyon")
                good = "scout-extras-17.0" if feature else "halcyon-17.0"
                bad = "halcyon-17.0" if feature else "scout-extras-17.0"
                self.assertEqual(item.get("upstream"), f"refs/heads/{good}")
                item.set("upstream", f"refs/heads/{bad}")
                file = self.root / "mixed.xml"
                doc.write(file)
                with patch.object(scout, "MANIFEST", file), self.assertRaisesRegex(
                        ValueError, "expected a published Scout project"):
                    scout.plan()

    def test_no_private_or_duplicate_projects(self):
        file = self.root / "scout.xml"
        for path in ("device/motorola/scout-kernel", "vendor/motorola/scout", "frameworks/base"):
            doc = ET.parse(scout.MANIFEST)
            doc.find("project").set("path", path)
            doc.write(file)
            with self.assertRaises(ValueError):
                scout.read_manifest(file)

    def test_install_idempotent_and_no_overwrite(self):
        repo = self.root / ".repo/manifests"
        repo.mkdir(parents=True)
        (repo.parent / "manifest.xml").write_text("<manifest/>")
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/halcyonproject/manifest"],
                       cwd=repo, check=True)
        dest = self.root / scout.LOCAL
        scout.install(self.root)
        scout.install(self.root)
        self.assertEqual(dest.read_bytes(), scout.MANIFEST.read_bytes())
        dest.write_text("other")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            scout.install(self.root)
        self.assertEqual(dest.read_text(), "other")
        (dest.parent / "scout_forks.xml").touch()
        with self.assertRaisesRegex(ValueError, "other local"):
            scout.install(self.root)

    def test_effective_manifest(self):
        doc = ET.parse(scout.MANIFEST).getroot()
        for name, org in (("lineage", "LineageOS"), ("halcyon", "halcyonproject")):
            ET.SubElement(doc, "remote", name=name, fetch="https://github.com/" + org)
        for ext in doc.findall("extend-project"):
            ext.tag = "project"
            if not ext.get("remote"):
                ext.set("remote", "lineage" if ext.get("name").startswith("android_") else "halcyon")
        check_manifest.validate(ET.tostring(doc))
        doc.find("project").set("revision", "0" * 40)
        with self.assertRaisesRegex(ValueError, "revision"):
            check_manifest.validate(ET.tostring(doc))

    def test_shell_syntax_and_arguments(self):
        for file in TOOLS.rglob("*.sh"):
            subprocess.run(["bash", "-n", file], check=True)
        for command in (["server_fetch_all.sh", "relative"], ["build_server/build.sh", ".", "bad"],
                        ["build_server/release.sh"]):
            result = subprocess.run(["bash", TOOLS / command[0], *command[1:]], capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_device_report(self):
        adb = self.root / "adb"
        adb.write_text("""#!/usr/bin/env bash
[[ $1 == -s && $2 == demo && $3 == shell ]] || exit 2
case "$4 $5" in
    "getprop ro.product.device") echo "$PHONE" ;;
    "getprop ro.halcyon.version") echo 17.0 ;;
    "getprop ro.build.version.release") echo 17 ;;
    "getprop ro.build.type") echo userdebug ;;
    "getprop sys.boot_completed") echo 1 ;;
    "getprop ro.boot.slot_suffix") echo _a ;;
    "getenforce ") echo "$POLICY" ;;
    *) exit 3 ;;
esac
""")
        adb.chmod(0o755)
        for phone, policy, code in (("scout", "Enforcing", 0), ("other", "Enforcing", 1),
                                    ("scout", "Permissive", 1)):
            env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ["PATH"],
                       PHONE=phone, POLICY=policy)
            result = subprocess.run(["bash", TOOLS / "device_status.sh", "demo"], env=env, capture_output=True)
            self.assertEqual(result.returncode, code)

    def package(self, metadata="pre-device=scout\nota-type=AB\n", magic=b"CrAU", bad_hash=False):
        file = self.root / "halcyon_scout-test.zip"
        payload = struct.pack(">4sQQI", magic, 2, 4, 0) + b"mock" + b"data"
        digest = hashlib.sha256(payload).digest()
        encoded = "wrong" if bad_hash else base64.b64encode(digest).decode()
        with zipfile.ZipFile(file, "w") as output:
            output.writestr(ota.METADATA, metadata)
            output.writestr("payload.bin", payload)
            output.writestr(ota.PROPS, f"FILE_SIZE={len(payload)}\nFILE_HASH={encoded}\n")
        actual = hashlib.sha256(file.read_bytes()).hexdigest()
        file.with_name(file.name + ".sha256sum").write_text(f"{actual}  {file.name}\n")
        return file, actual

    def test_ota_checksums(self):
        file, digest = self.package()
        self.assertEqual(ota.inspect(file), digest)
        self.assertEqual(ota.inspect(file, digest), digest)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            ota.inspect(file, "0" * 64)
        file.with_name(file.name + ".sha256sum").write_text(f"{digest}  other.zip\n")
        with self.assertRaisesRegex(ValueError, "filename"):
            ota.inspect(file)

    def test_reject_unsafe_metadata(self):
        for text in ("pre-device=other\nota-type=AB", "pre-device=scout\nota-type=BLOCK",
                     "pre-device=scout\nota-type=AB\nota-wipe=yes",
                     "pre-device=scout\nota-type=AB\npre-build=other",
                     "pre-device=other\npre-device=scout\nota-type=AB"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                ota.inspect(self.package(text)[0])

    def test_reject_bad_payload(self):
        with self.assertRaisesRegex(ValueError, "header"):
            ota.inspect(self.package(magic=b"fake")[0])
        with self.assertRaisesRegex(ValueError, "FILE_HASH"):
            ota.inspect(self.package(bad_hash=True)[0])


if __name__ == "__main__":
    unittest.main()
