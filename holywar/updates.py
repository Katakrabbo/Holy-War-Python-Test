"""Windows desktop updates from the public Holy War release channel."""
import hashlib
from http.client import HTTPException
import json
import re
import ssl
import subprocess
import sys
import webbrowser
from urllib.error import HTTPError, URLError
from pathlib import Path
from urllib.request import Request, urlopen

import certifi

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


def _open_update(url, timeout):
    context = ssl.create_default_context()
    context.load_verify_locations(cadata=certifi.contents())
    return urlopen(Request(url, headers={"User-Agent": "HolyWar", "Cache-Control": "no-cache"}),
                   timeout=timeout, context=context)


def _get_json(url):
    with _open_update(url, 6) as response:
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
        0, message, "Holy War - Aggiornamento obbligatorio", 0x13 if retry else 0x41)
    if retry and result == 7:  # IDNO
        try:
            webbrowser.open(f"https://github.com/{REPO}/releases/latest")
        except (OSError, webbrowser.Error):
            pass
    return result == (6 if retry else 1)


class DesktopUpdater:
    def __init__(self, version_file, data_dir):
        self.current = version_file.read_text().strip()
        self.cache = data_dir / "updates"
        self.minimum = self.cache / "minimum.txt"
        self.online = False
        self.notes = ""

    def log(self, error, stage):
        try:
            self.cache.mkdir(parents=True, exist_ok=True)
            (self.cache / "error.log").write_text(
                f"Holy War {self.current} - {stage} - {type(error).__name__}: {error}", encoding="utf8")
        except OSError:
            pass

    def allow_start(self):
        required = self.minimum.read_text().strip() if self.minimum.exists() else self.current
        while True:
            self.online = False
            stage = "Controllo della versione"
            try:
                release = latest_release()
                if not release:
                    raise ValueError("Nessuna versione stabile disponibile")
                tag = release["tag_name"]
                if release["draft"] or release["prerelease"] or not tag.startswith("v"):
                    raise ValueError("Invalid stable release")
                if version(tag[1:]) > version(required):
                    required = tag[1:]
                    self.cache.mkdir(parents=True, exist_ok=True)
                    temp = self.minimum.with_suffix(".tmp")
                    temp.write_text(required, encoding="ascii")
                    temp.replace(self.minimum)
                if version(tag[1:]) < version(required):
                    raise ValueError("Required release unavailable")
                if tag == "v" + self.current:
                    self.notes = (release.get("body") or "").strip()
                    self.online = True
                    return True
                if version(self.current) > version(tag[1:]):
                    raise ValueError(f"La versione installata {self.current} supera la versione pubblicata {tag[1:]}.")
                stage = "Verifica della release"
                asset = select_asset(release, self.current)
                if not asset:
                    raise ValueError("Missing or invalid installer")
                if not _ask(f"Holy War {self.current} richiede la versione {required}.\n\n"
                            "Premi OK per scaricare e installare l'aggiornamento. "
                            "Il gioco si riaprirà automaticamente. Annulla per uscire."):
                    return False
                stage = "Download, verifica o avvio del programma di installazione"
                self.install(asset)
                return False
            except (OSError, HTTPException, ValueError, TypeError, KeyError, AttributeError) as error:
                self.log(error, stage)
                detail = str(error) or type(error).__name__
                reason = error.reason if isinstance(error, URLError) else error
                if isinstance(reason, ssl.SSLCertVerificationError):
                    detail = ("Certificato HTTPS non verificato. Controlla data e ora di Windows. "
                              "Se anche il browser segnala un errore, interrompi il download.")
                if isinstance(error, HTTPError) and error.code in (403, 429):
                    detail = f"GitHub ha rifiutato la richiesta (HTTP {error.code}). Riprova più tardi."
                message = (f"Serve Holy War {required} per giocare."
                           if version(self.current) < version(required)
                           else "Per giocare devi completare la verifica online.")
                if not _ask(f"{message}\n"
                            f"{stage}: {detail[:250]}\n\n"
                            "Sì per riprovare.\nNo per aprire la pagina ufficiale su GitHub "
                            "e scaricare HolyWar-Setup manualmente.\nAnnulla per uscire.", retry=True):
                    return False

    def install(self, asset):
        name, url, digest, size = asset
        setup = self.cache / name
        if not setup.exists() or checksum(setup) != digest:
            partial = setup.with_suffix(".part")
            try:
                with _open_update(url, 90) as response, partial.open("wb") as out:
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
