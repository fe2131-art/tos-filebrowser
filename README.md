# File Browser for TOS 7 (TerraMaster App Center package)

A TOS 7 **Docker application package** for [File Browser](https://filebrowser.org/) —
a web-based file manager — for TerraMaster NAS devices running TOS 7.0+.

File Browser lets you browse, upload, download, preview, edit and share the
files stored on your NAS from any web browser, with multi-user accounts and
permission controls.

## Package contents

The submitted package (`filebrowser.tar.gz`, attached to this repository's
Releases) follows the TOS 7 Application Development Guide, Chapter 9
(Docker Development) and contains exactly four files:

| File | Description |
|---|---|
| `config.ini` | Application metadata (JSON) |
| `filebrowser.lang` | Multilingual listing text (26 languages) |
| `filebrowser.svg` | Application icon (original artwork, drawn for this package) |
| `docker-compose.yml` | Container orchestration (Compose Spec 3.8) |

The package runs the **official upstream Docker image**
`filebrowser/filebrowser:v2.63.23` (multi-architecture: `linux/amd64` +
`linux/arm64`), pinned to a fixed version tag. It runs as the non-root user
`1000:1000`, uses no privileged mode and no host networking, and stores all
data under the TOS application data root (`DockerAppData/filebrowser/`):

- `config/` — File Browser settings (`settings.json`)
- `database/` — the user database (`filebrowser.db`)
- `srv/` — the file root served by the web UI

Web UI port: **18080** (host) → 80 (container). A health check based on the
image's own `/healthcheck.sh` is configured.

Separate packages are provided per architecture (the only difference is the
`platform` field in `config.ini`, as required by the TOS Developer Platform):

- `filebrowser_x86_64.tar.gz` — for x86_64 TNAS models
- `filebrowser_aarch64.tar.gz` — for ARM64 TNAS models (requires the TOS
  built-in Docker Manager / DockerEngine app)

Both packages pass the official `TOSAppSelfTestingTool` v1.0.3
specification check (`-c`) with "check passed".

## First run

1. Install **DockerEngine** from the TOS App Center (required dependency).
2. Install this app from the App Center and open it.
3. On first launch an administrator account is created automatically.
   The initial password is printed in the container log — sign in and
   change it immediately.
4. Place the files you want to manage into the app's `srv` data folder
   (or adjust the served root in File Browser's settings).

## Building the package

```bash
python3 build_package.py --publisher "<your registered developer name>"
```

This regenerates `dist/<platform>/filebrowser.tar.gz` (plus `.sha256`)
from the sources in `src/`. The publisher string must match the developer
name registered on the [TOS Developer Platform](https://developer.terra-master.com).

## Support

Questions and issues about **this package** (not the upstream project):
please open an issue in this repository.

Upstream project: https://github.com/filebrowser/filebrowser

## License & attribution

File Browser is developed by the File Browser project contributors and is
licensed under the **Apache License, Version 2.0**. The full upstream
license text is included in this repository as `upstream-LICENSE.txt`;
the upstream source code is available at
https://github.com/filebrowser/filebrowser.

This repository contains only the TOS packaging files (metadata, listing
text, icon, compose configuration and the build script), provided under
the Apache License, Version 2.0 as well. "File Browser" is the name of the
upstream open-source project; this package is a community packaging of it
for TerraMaster TOS and is not an official File Browser project release.
