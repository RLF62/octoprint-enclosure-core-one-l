#!/usr/bin/env python3
"""Restore Rick's Core One L Enclosure customizations from the public repository.

Run with OctoPrint's Python, for example:
  /opt/octopi/oprint/bin/python restore.py --apply
"""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile
from datetime import datetime
from importlib.metadata import version
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/RLF62/octoprint-enclosure-core-one-l/main/"
PLUGIN_VERSION = "4.13.2"
FILES = (
    "__init__.py",
    "static/js/enclosure.js",
    "templates/enclosure_settings.jinja2",
    "templates/enclosure_tab.jinja2",
)
MAX_BYTES = 1024 * 1024


def download(name):
    with urlopen(BASE + name, timeout=15) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Download is too large")
    return data


def load_manifest():
    manifest = json.loads(download("update.json"))
    if manifest.get("plugin_version") != PLUGIN_VERSION:
        raise ValueError("Unexpected plugin version in manifest")
    if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}\.\d+", manifest.get("version", "")):
        raise ValueError("Invalid update version")
    if not re.fullmatch(r"[0-9a-f]{64}", manifest.get("archive_sha256", "")):
        raise ValueError("Invalid archive checksum")
    return manifest


def plugin_path():
    from importlib.util import find_spec
    spec = find_spec("octoprint_enclosure")
    if not spec or not spec.submodule_search_locations:
        raise RuntimeError("Enclosure plugin is not installed")
    if version("OctoPrint-Enclosure") != PLUGIN_VERSION:
        raise RuntimeError("This update supports Enclosure 4.13.2 only")
    return Path(next(iter(spec.submodule_search_locations)))


def ensure_idle():
    """A running print must never be interrupted for this restore."""
    import requests
    import yaml
    config = yaml.safe_load((Path.home() / ".octoprint/config.yaml").read_text())
    key = config.get("api", {}).get("key")
    if not key:
        raise RuntimeError("OctoPrint API key is unavailable; check printer manually")
    try:
        response = requests.get(
            "http://127.0.0.1:5000/api/job",
            headers={"X-Api-Key": key}, timeout=5
        )
        response.raise_for_status()
        state = response.json().get("state", "")
    except requests.RequestException as exc:
        raise RuntimeError("Could not confirm printer is idle") from exc
    if state not in ("Offline", "Operational", "Ready"):
        raise RuntimeError("Printer is not idle: " + state)
    return key


def unpack_verified(archive, base):
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as bundle:
        members = bundle.getmembers()
        expected = {"octoprint_enclosure/" + name for name in FILES}
        if {member.name for member in members} != expected:
            raise ValueError("Unexpected files in update archive")
        for member in members:
            if not member.isfile() or member.size > MAX_BYTES:
                raise ValueError("Invalid update archive member")
            relative = member.name.removeprefix("octoprint_enclosure/")
            result[base / relative] = bundle.extractfile(member).read()
    compile(result[base / "__init__.py"], str(base / "__init__.py"), "exec")
    return result


def apply_update(base, manifest):
    archive = download("core-one-l-files.tar.gz")
    if hashlib.sha256(archive).hexdigest() != manifest["archive_sha256"]:
        raise ValueError("Archive checksum mismatch")
    updates = unpack_verified(archive, base)
    marker = base / ".core_one_patch_version"
    with tempfile.TemporaryDirectory(prefix="enclosure-backup-") as work:
        # Keep this backup in OctoPrint's data directory after all files pass validation.
        backup_root = Path.home() / ".octoprint" / "data" / "enclosure_core_one_l"
        backup = backup_root / ("before-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
        backup.mkdir(parents=True, exist_ok=False)
        for target, content in updates.items():
            if not target.exists():
                raise FileNotFoundError(str(target))
            old = backup / target.relative_to(base)
            old.parent.mkdir(parents=True, exist_ok=True)
            old.write_bytes(target.read_bytes())
        try:
            for target, content in updates.items():
                temporary = target.with_name(target.name + ".core-one-new")
                temporary.write_bytes(content)
                os.chmod(temporary, target.stat().st_mode)
                os.replace(temporary, target)
            marker.write_text(manifest["version"] + "\n")
        except Exception:
            for target in updates:
                old = backup / target.relative_to(base)
                if old.exists():
                    target.write_bytes(old.read_bytes())
            raise
    print("Installed", manifest["version"], "with backup at", backup)


def restart_octoprint(api_key):
    import requests
    response = requests.post(
        "http://127.0.0.1:5000/api/system/commands/core/restart",
        headers={"X-Api-Key": api_key}, timeout=8
    )
    if response.status_code != 204:
        raise RuntimeError("Installed, but restart request failed; restart OctoPrint from its System menu")
    print("OctoPrint restart requested")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Install the verified update")
    parser.add_argument("--no-restart", action="store_true", help="Let the web UI restart OctoPrint")
    args = parser.parse_args()
    base = plugin_path()
    manifest = load_manifest()
    print("Enclosure", PLUGIN_VERSION, "GitHub update", manifest["version"])
    if not args.apply:
        print("Check only; pass --apply to install")
        return
    key = ensure_idle()
    apply_update(base, manifest)
    if not args.no_restart:
        restart_octoprint(key)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Enclosure update failed:", exc, file=sys.stderr)
        sys.exit(1)
