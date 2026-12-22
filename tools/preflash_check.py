#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Inspect one Scout full OTA offline. Never flash, extract or modify the archive."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
import struct
import sys
import zipfile
import zlib

METADATA = "META-INF/com/android/metadata"
PROPS = "payload_properties.txt"
BLOCK = 1024 * 1024


def expected_hash(archive, supplied):
    if supplied is None:
        sidecar = archive.with_name(archive.name + ".sha256sum")
        line = sidecar.read_text().rstrip("\r\n")
        match = re.fullmatch(r"([0-9A-Fa-f]{64}) [ *](.+)", line)
        if not match or match.group(2) != archive.name:
            raise ValueError("Expected one sha256sum entry for the exact archive filename")
        supplied = match.group(1)
    if not re.fullmatch(r"[a-fA-F0-9]{64}", supplied):
        raise ValueError("Provide a 64-character SHA-256 hex digest")
    return supplied.lower()


def properties(ota, name):
    if ota.getinfo(name).file_size > BLOCK:
        raise ValueError(f"Oversized {name}")
    result = {}
    for line in ota.read(name).decode().splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition("=")
        if not key or not sep or key in result:
            raise ValueError(f"Malformed or duplicate entry in {name}")
        result[key] = value
    return result


def inspect(archive, supplied=None):
    expected = expected_hash(archive, supplied)
    checksum = hashlib.sha256()
    with archive.open("rb") as raw:
        for data in iter(lambda: raw.read(BLOCK), b""):
            checksum.update(data)
        if checksum.hexdigest() != expected:
            raise ValueError("Archive SHA-256 mismatch")
        raw.seek(0)
        with zipfile.ZipFile(raw) as ota:
            names = ota.namelist()
            if len(names) != len(set(names)):
                raise ValueError("Duplicate ZIP entries")
            meta = properties(ota, METADATA)
            if meta.get("pre-device") != "scout" or meta.get("ota-type") != "AB":
                raise ValueError("Expected pre-device=scout and ota-type=AB")
            if any(k in meta for k in ("pre-build", "pre-build-incremental")):
                raise ValueError("Incremental packages require separate source-build verification")
            if any(meta.get(k) == "yes" for k in ("ota-wipe", "ota-downgrade", "spl-downgrade")):
                raise ValueError("Wipe or downgrade package requires separate review")
            props = properties(ota, PROPS)
            info = ota.getinfo("payload.bin")
            if (info.compress_type != zipfile.ZIP_STORED
                    or props.get("FILE_SIZE") != str(info.file_size)):
                raise ValueError("Expected stored payload matching FILE_SIZE")
            digest = hashlib.sha256()
            with ota.open(info) as stream:
                header = stream.read(24)
                if len(header) < 24:
                    raise ValueError("Truncated payload")
                magic, version, manifest_size, signature_size = struct.unpack(">4sQQI", header)
                if (magic != b"CrAU" or version != 2 or not manifest_size
                        or 24 + manifest_size + signature_size >= info.file_size):
                    raise ValueError("Invalid payload header or length")
                digest.update(header)
                for data in iter(lambda: stream.read(BLOCK), b""):
                    digest.update(data)
            if props.get("FILE_HASH") != base64.b64encode(digest.digest()).decode():
                raise ValueError("Payload FILE_HASH mismatch")
            for name in names:
                if name in (METADATA, PROPS, "payload.bin"):
                    continue
                with ota.open(name) as stream:
                    while stream.read(BLOCK):
                        pass  # Read to EOF so zipfile verifies the CRC.
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ota", type=Path, help="one full OTA ZIP")
    parser.add_argument("--sha256", help="trusted hash, otherwise read adjacent .sha256sum")
    args = parser.parse_args()
    try:
        digest = inspect(args.ota, args.sha256)
    except (OSError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile, zlib.error, EOFError) as exc:
        sys.exit(f"Scout OTA: {exc}")
    print(f"Scout full A/B OTA structure and hashes verified. SHA-256 {digest}")
    print("Signing identity, partition compatibility and boot safety remain unverified.")
