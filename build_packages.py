#!/usr/bin/env python3
"""Rebuild the filebrowser TOS packages deterministically into dist/."""
import gzip, hashlib, io, json, re, tarfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
KEY = "filebrowser"; APP_ID = "filebrowser-fe2131art"; VERSION = "2.63.23"
HOST_PORT = 18080; PUBLISHER = "fe2131-art"
HELP_URL = "https://filebrowser.org/"; OFFICIAL_URL = "https://filebrowser.org/"
PLATFORMS = ("x86_64", "aarch64")
DISCLOSURE = ' Privacy policy: this package stores all application data only in its TOS data folder on this NAS. The packager collects no personal data, and no data is shared with third parties except as stated in the third-party API disclosure below. Data is retained until the user deletes it in the application or uninstalls with data deletion; users can access, correct and delete their data through the application and the NAS file manager, which is also the deletion channel. Security measures: keep the NAS and this application updated and use it on a trusted network as described above. Licence: packaged unmodified from the official upstream Docker image under the Apache-2.0 licence; the full licence text is in the public source repository (upstream-LICENSE.txt) and all trademarks belong to their owners. This package makes no third-party API calls and sends no data off the NAS; file sharing links are served by this NAS itself.'
def config_ini(platform):
    cfg = {"id": APP_ID, "icon": f"/images/icons/{APP_ID}.svg",
        "publisher": PUBLISHER, "path": "http://${ip}:%d" % HOST_PORT,
        "exec": True, "open_path": True, "resize": True, "maxmin": True,
        "width": 0, "height": 0, "help": HELP_URL, "version": VERSION,
        "beta": False, "low_version": "TOS7.0", "category": ["Utilities"],
        "depend": ["DockerEngine"], "relation": ["docker", "DockerEngine"],
        "platform": platform, "official": OFFICIAL_URL,
        "application_type": "docker", "system_id": "", "package": "",
        "compose_project": APP_ID, "user": APP_ID,
        "allow_open_in_mobile": False}
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"
def inject(lang):
    block = DISCLOSURE.replace('"', "'")
    out = []
    for line in lang.splitlines():
        m = re.match(r'^(\s*descript\s*=\s*")(.*)("\s*)$', line)
        if m and "Privacy policy:" not in m.group(2):
            line = m.group(1) + m.group(2) + block + m.group(3)
        else:
            m2 = re.match(r"^(\s*descript\s*=\s*)(\S.*)$", line)
            if m2 and "Privacy policy:" not in m2.group(2):
                line = m2.group(1) + m2.group(2) + block
        out.append(line)
    return "\n".join(out) + ("\n" if lang.endswith("\n") else "")
def render_files(platform):
    src = ROOT / "src" / KEY
    lang = (src / f"{KEY}.lang").read_text(encoding="utf-8")
    assert "__PUBLISHER__" in lang
    lang = inject(lang).replace("__PUBLISHER__", PUBLISHER)
    compose = (src / "docker-compose.yml").read_text(encoding="utf-8")
    assert "__APP_ID__" in compose
    compose = compose.replace("__APP_ID__", APP_ID)
    icon = (src / f"{KEY}.svg").read_bytes()
    return {"config.ini": config_ini(platform), f"{APP_ID}.lang": lang,
            f"{APP_ID}.svg": icon, "docker-compose.yml": compose}
def write_tar(tar_path, files):
    with open(tar_path, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for name in sorted(files):
                    data = files[name]
                    if isinstance(data, str): data = data.encode("utf-8")
                    info = tarfile.TarInfo(name); info.size = len(data)
                    info.mtime = 0; info.uid = info.gid = 0
                    info.uname = info.gname = ""; info.mode = 0o644
                    tar.addfile(info, io.BytesIO(data))
def main():
    for platform in PLATFORMS:
        out = ROOT / "dist" / platform
        out.mkdir(parents=True, exist_ok=True)
        tar_path = out / f"{APP_ID}.tar.gz"
        write_tar(tar_path, render_files(platform))
        print(platform, hashlib.sha256(tar_path.read_bytes()).hexdigest())
if __name__ == "__main__":
    main()
