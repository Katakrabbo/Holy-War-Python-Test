"""Windows desktop updates from the public Holy War release channel."""
import hashlib
from http.client import HTTPException
import json
import re
import subprocess
import sys
from urllib.error import HTTPError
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


def _get_json(url):
    with urlopen(Request(url, headers={"User-Agent": "HolyWar"}), timeout=6) as response:
        return json.load(response)


def latest_release():
    try:
        return _get_json(LATEST)
    except HTTPError as exc:
        # A deleted release and an inaccessible repository can both return 404.
        if exc.code == 404 and _get_json(LATEST.removesuffix("/latest")) == []:
            return None
        raise


def _ask(message, retry=False):
    import ctypes

    result = ctypes.windll.user32.MessageBoxW(
        0, message, "Holy War - Aggiornamento obbligatorio", 0x15 if retry else 0x41)
    return result == (4 if retry else 1)


class DesktopUpdater:
    def __init__(self, version_file, data_dir):
        self.current = version_file.read_text().strip()
        self.cache = data_dir / "updates"
        self.minimum = self.cache / "minimum.txt"
        self.online = False
        self.notes = ""

    def log(self, error):
        try:
            (self.cache / "error.log").write_text(str(error), encoding="utf8")
        except OSError:
            pass

    def allow_start(self):
        required = self.minimum.read_text().strip() if self.minimum.exists() else self.current
        while True:
            release = None
            try:
                release = latest_release()
                if release is not None:
                    tag = release["tag_name"]
                    if release["draft"] or release["prerelease"] or not tag.startswith("v"):
                        raise ValueError("Invalid stable release")
                    if version(tag[1:]) > version(required):
                        required = tag[1:]
                        self.cache.mkdir(parents=True, exist_ok=True)
                        temp = self.minimum.with_suffix(".tmp")
                        temp.write_text(required, encoding="ascii")
                        temp.replace(self.minimum)
                    if tag == "v" + self.current:
                        self.notes = (release.get("body") or "").strip()
                self.online = True
            except (OSError, HTTPException, ValueError, TypeError, KeyError, AttributeError) as error:
                self.log(error)
                release = None
                self.online = False

            if version(self.current) >= version(required):
                return True
            try:
                if not release or release["tag_name"] != "v" + required:
                    raise ValueError("Required release unavailable")
                asset = select_asset(release, self.current)
                if not asset:
                    raise ValueError("Missing or invalid installer")
                if not _ask(f"Holy War {self.current} richiede la versione {required}.\n\n"
                            "Premi OK per scaricare e installare l'aggiornamento. "
                            "Il gioco si riaprirà automaticamente. Annulla per uscire."):
                    return False
                self.install(asset)
                return False
            except (OSError, HTTPException, ValueError, TypeError, KeyError) as error:
                self.log(error)
                if not _ask(f"Serve Holy War {required} per giocare.\n"
                            "Aggiornamento non disponibile o non verificato. "
                            "Controlla la connessione e riprova, oppure annulla per uscire.", retry=True):
                    return False

    def install(self, asset):
        name, url, digest, size = asset
        setup = self.cache / name
        if not setup.exists() or checksum(setup) != digest:
            partial = setup.with_suffix(".part")
            try:
                with urlopen(url, timeout=30) as response, partial.open("wb") as out:
                    while chunk := response.read(1024 * 512):
                        if out.tell() + len(chunk) > size:
                            raise ValueError("Unexpected installer size")
                        out.write(chunk)
                if partial.stat().st_size != size or checksum(partial) != digest:
                    raise ValueError("Invalid installer")
                partial.replace(setup)
            finally:
                partial.unlink(missing_ok=True)
        if checksum(setup) != digest:
            raise ValueError("Invalid installer")
        subprocess.Popen([str(setup), "/SILENT", "/NORESTART", "/SUPPRESSMSGBOXES",
                          "/NOCLOSEAPPLICATIONS", "/NORESTARTAPPLICATIONS", "/HOLYWARUPDATE=1",
                          f"/DIR={Path(sys.executable).parent}"], cwd=setup.parent)
