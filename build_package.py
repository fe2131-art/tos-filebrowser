#!/usr/bin/env python3
"""Build the TOS 7 Docker package for File Browser (dual-arch).

Produces, for each platform (x86_64 / aarch64):
  dist/<platform>/filebrowser.tar.gz        - exactly 4 files at archive root
  dist/<platform>/filebrowser.tar.gz.sha256 - checksum (recommended by ch.15)
  dist/<platform>/unpacked/                 - the same 4 files, for -c dir check

The only per-platform difference is config.ini's "platform" field; the
upstream image filebrowser/filebrowser:v2.63.23 is multi-arch.

Usage:
  python3 build_package.py [--publisher "Developer Name"]
The publisher MUST match the developer name registered on
https://developer.terra-master.com (guide ch.15 step 1). The default is a
placeholder handle; rebuild with the real name before submitting.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
DIST = HERE / "dist"
APP_ID = "filebrowser"
UPSTREAM_VERSION = "2.63.23"
PLATFORMS = ("x86_64", "aarch64")
HOST_PORT = 18080


def config_ini(publisher: str, platform: str) -> str:
    cfg = {
        "id": APP_ID,
        "icon": f"/images/icons/{APP_ID}.svg",
        "publisher": publisher,
        "path": "http://${ip}:%d" % HOST_PORT,
        "exec": True,
        "open_path": True,
        "resize": True,
        "maxmin": True,
        "width": 0,
        "height": 0,
        "help": "https://filebrowser.org/",
        "version": UPSTREAM_VERSION,
        "beta": False,
        "low_version": "TOS7.0",
        "category": ["Utilities"],
        "depend": ["DockerEngine"],
        "relation": ["docker", "DockerEngine"],
        "platform": platform,
        "official": "https://filebrowser.org/",
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": APP_ID,
        "user": APP_ID,
        "allow_open_in_mobile": False,
    }
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def build(publisher: str) -> None:
    lang_template = (SRC / "filebrowser.lang").read_text(encoding="utf-8")
    lang_text = lang_template.replace("__PUBLISHER__", publisher)
    assert "__PUBLISHER__" not in lang_text

    for platform in PLATFORMS:
        stage = DIST / platform / "unpacked"
        if stage.parent.exists():
            shutil.rmtree(stage.parent)
        stage.mkdir(parents=True)

        files = {
            "config.ini": config_ini(publisher, platform),
            f"{APP_ID}.lang": lang_text,
            f"{APP_ID}.svg": (SRC / "filebrowser.svg").read_text(encoding="utf-8"),
            "docker-compose.yml": (SRC / "docker-compose.yml").read_text(encoding="utf-8"),
        }
        for name, text in files.items():
            with open(stage / name, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)

        tar_path = DIST / platform / f"{APP_ID}.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tar:
            for name in files:
                tar.add(stage / name, arcname=name)
        digest = hashlib.sha256(tar_path.read_bytes()).hexdigest()
        (DIST / platform / f"{APP_ID}.tar.gz.sha256").write_text(
            f"{digest}  {APP_ID}.tar.gz\n", encoding="utf-8")
        print(f"{platform}: {tar_path}  sha256={digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", default="fe2131-art",
                        help="developer name as registered on the TOS "
                             "Developer Platform (placeholder default)")
    args = parser.parse_args()
    build(args.publisher)
