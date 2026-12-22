"""Windows desktop updates from the public Holy War release channel."""
import hashlib
import json
import re
import subprocess
import sys
import threading
from pathlib import Path
from urllib.request import Request, urlopen

REPO = "Katakrabbo/Holy-War-Python-Test"
LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"


def version(value):
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", value):
        raise ValueError("Invalid version")
    return tuple(map(int, value.split(".")))


def select_asset(release, current):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not tag.startswith("v"):
        return None
    if version(tag[1:]) <= version(current):
        return None
    name = f"HolyWar-Setup-{tag[1:]}.exe"
    url = f"https://github.com/{REPO}/releases/download/{tag}/{name}"
    for asset in release["assets"]:
        digest = asset.get("digest") or ""
        if (asset["name"] == name and asset["browser_download_url"] == url
                and re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
                and 0 < asset["size"] <= 1024**3):
            return name, url, digest[7:], asset["size"]
    return None


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class DesktopUpdater(threading.Thread):
    def __init__(self, version_file, data_dir):
        super().__init__(daemon=True, name="holywar-updater")
        self.version_file = version_file
        self.cache = data_dir / "updates"
        self.ready = None

    def log(self, error):
        try:
            (self.cache / "error.log").write_text(str(error), encoding="utf8")
        except OSError:
            pass

    def run(self):
        try:
            self.cache.mkdir(parents=True, exist_ok=True)
            current = self.version_file.read_text().strip()
            with urlopen(Request(LATEST, headers={"User-Agent": "HolyWar"}), timeout=6) as response:
                asset = select_asset(json.load(response), current)
            if not asset:
                return
            name, url, digest, size = asset
            setup = self.cache / name
            if not setup.exists() or checksum(setup) != digest:
                partial = setup.with_suffix(".part")
                with urlopen(url, timeout=30) as response, partial.open("wb") as out:
                    while chunk := response.read(1024 * 512):
                        if out.tell() + len(chunk) > size:
                            raise ValueError("Unexpected installer size")
                        out.write(chunk)
                if partial.stat().st_size != size or checksum(partial) != digest:
                    partial.unlink()
                    raise ValueError("Invalid installer")
                partial.replace(setup)
            self.ready = setup, digest
        except Exception as error:
            self.log(error)

    def install_on_exit(self):
        if not self.ready:
            return
        setup, digest = self.ready
        try:
            if checksum(setup) == digest:
                subprocess.Popen([str(setup), "/SILENT", "/NORESTART", "/SUPPRESSMSGBOXES",
                                  "/NOCLOSEAPPLICATIONS", "/NORESTARTAPPLICATIONS",
                                  f"/DIR={Path(sys.executable).parent}"], cwd=setup.parent)
        except OSError as error:
            self.log(error)
