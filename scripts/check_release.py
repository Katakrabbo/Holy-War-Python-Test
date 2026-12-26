"""Fail closed before Inno Setup reads the Windows distribution tree."""
import json
import filecmp
import os
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = re.compile(
    rb"(?i)(?:[a-z]:[\\/]users[\\/]|-----BEGIN [\w ]*PRIVATE KEY-----|"
    rb"github_pat_[\w]{30,}|\bgh[pousr]_[\w]{30,}|AKIA[A-Z0-9]{16}|"
    rb"""(?:["\x27](?:clientSecret|encryptionKey|api[_-]?key|access[_-]?token|password)["']|\b(?:clientSecret|encryptionKey|api[_-]?key|access[_-]?token|password)\b)\s*[:=]\s*["'][^"'\r\n]{8,}["'])"""
)


def private_values():
    result = []
    config = ROOT / "multiplayer/eos.settings.json"
    if config.exists():
        data = json.loads(config.read_text(encoding="utf-8-sig"))
        result.extend(v for k, v in data.items() if k != "environment" and v)
    result.extend(os.environ[key] for key in ("GH_TOKEN", "GITHUB_TOKEN") if os.getenv(key))
    return [v.encode(enc) for v in result for enc in ("utf8", "utf-16le")]


def audit(folder, allowed, secrets, public=None):
    remaining = set(allowed)
    client = "multiplayer/eos.public.json"
    if public is not None:
        remaining.add(client)
    for path in [folder, *folder.rglob("*")]:
        if getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Collegamento nel pacchetto")
        if path.is_dir():
            continue
        name = path.relative_to(folder).as_posix()
        if path.name.lower() == "eos.settings.json":
            raise ValueError(f"File privato vietato nel pacchetto: {name}")

        if name not in remaining:
            raise ValueError(f"File non autorizzato nel pacchetto: {name}")
        remaining.remove(name)
        data = path.read_bytes()
        if name == client:
            if data != public:
                raise ValueError("Configurazione EOS inattesa")
            # Product, sandbox and deployment IDs are shared with development.
            data = json.loads(data)["clientSecret"].encode() + b" " + json.loads(data)["clientId"].encode()
        if any(s in data for s in secrets) or PRIVATE.search(data) or PRIVATE.search(data.replace(b"\0", b"")):
            raise ValueError(f"Possibili dati privati in {name}")
    if remaining:
        raise ValueError(
            "File mancanti nel pacchetto:\n" +
            "\n".join(sorted(remaining))
        )


def audit_git(secrets):
    tracked = subprocess.check_output(["git", "ls-files", "--stage", "-z"], cwd=ROOT)
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for entry in tracked.split(b"\0"):
            if not entry:
                continue
            meta, filename = entry.split(b"\t", 1)
            mode, oid, stage = meta.split()
            path = Path(os.fsdecode(filename))
            if mode not in (b"100644", b"100755") or stage != b"0":
                raise ValueError("Tipo file Git non previsto o conflitto")
            if path.name.lower().startswith((".env", "eos.settings.json", "eos.public.json")) or path.suffix.lower() in {
                ".pem", ".key", ".pfx", ".p12", ".exe", ".pdb", ".log"
            }:
                raise ValueError("File riservato tracciato da Git")
            git.stdin.write(oid + b"\n")
            git.stdin.flush()
            _, kind, size = git.stdout.readline().split()
            data = git.stdout.read(int(size))
            if kind != b"blob" or git.stdout.read(1) != b"\n":
                raise ValueError("Oggetto Git non valido")
            if any(secret in data for secret in secrets) or PRIVATE.search(data):
                raise ValueError(f"Possibili dati privati nel file Git: {path.as_posix()}")
        git.stdin.close()
        if git.wait():
            raise ValueError("Verifica Git incompleta")


def verify_shortcuts(target):
    script = r"""
    $ErrorActionPreference = 'Stop'
    Add-Type -AssemblyName System.Drawing
    $shell = New-Object -ComObject WScript.Shell
    $exe = Join-Path $env:HW_CHECK_DIR 'HolyWar.exe'
    foreach ($kind in 'start','desktop') {
        $path = Join-Path $env:HW_CHECK_DIR "check-links\$kind\Holy War.lnk"
        if (!(Test-Path -LiteralPath $path)) { throw "Missing $kind shortcut" }
        $link = $shell.CreateShortcut($path)
        if ($link.TargetPath -ne $exe -or $link.WorkingDirectory -ne $env:HW_CHECK_DIR) {
            throw "Wrong $kind shortcut destination"
        }
        if ($link.IconLocation -notin @("$exe,0", "$exe, 0")) {
            throw "Wrong $kind icon: $($link.IconLocation)"
        }
    }
    $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($exe)
    if (!$icon) { throw 'Missing executable icon' }
    $icon.Dispose()
    """
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                   env=dict(os.environ, HW_CHECK_DIR=str(target)), check=True, timeout=30,
                   creationflags=subprocess.CREATE_NO_WINDOW)


def verify_installer(folder, installer, version, *, temp_root=None):
    with tempfile.TemporaryDirectory(prefix="HolyWar-check-", dir=temp_root) as temp:
        target = Path(temp) / "Giochi e avventure à" / "Holy War"
        subprocess.run([
            str(installer), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
            "/NOCLOSEAPPLICATIONS", "/NORESTARTAPPLICATIONS", "/HOLYWARCHECK=1",
            "/TASKS=desktopicon", f"/DIR={target}",
        ], check=True, timeout=180, creationflags=subprocess.CREATE_NO_WINDOW)
        verify_shortcuts(target)
        expected = {p.relative_to(folder) for p in folder.rglob("*") if p.is_file()}
        actual = {p.relative_to(target) for p in target.rglob("*") if p.is_file()}
        for kind in ("start", "desktop"):
            actual.remove(Path("check-links", kind, "Holy War.lnk"))
        if expected != actual:
            raise ValueError(f"File mancanti o inattesi nel setup: {expected ^ actual}")
        for name in expected:
            if not filecmp.cmp(folder / name, target / name, shallow=False):
                raise ValueError(f"File installato differente: {name}")
        if (target / "_internal/web_concept/version.txt").read_text().strip() != version:
            raise ValueError("Versione installata diversa da quella richiesta")
        print(f"Setup {version}: verificati {len(actual)} file installati.")


if __name__ == "__main__":
    from public_eos import PUBLIC, public_bytes

    if "--require-online" in sys.argv:
        public_bytes()
    files = Path(__file__).with_name("public_files.txt").read_text().splitlines()
    if "--git-only" not in sys.argv:
        folder = ROOT / "dist/release/HolyWar"
        public = public_bytes() if PUBLIC.exists() or "--git" in sys.argv else None
        if "--prepare" in sys.argv and public is not None:
            target = folder / "multiplayer/eos.public.json"
            # A previous audit may have failed after creating the file.
            # Leave existing files untouched for the exact comparison in audit().
            if not target.exists():
                with target.open("xb") as stream:
                    stream.write(public)
        audit(folder, files, private_values(), public)
        if "--verify-installer" in sys.argv:
            number = sys.argv[sys.argv.index("--verify-installer") + 1]
            if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", number):
                raise ValueError("Versione non valida")
            verify_installer(folder, ROOT / f"installer/dist/HolyWar-Setup-{number}.exe", number)
    if "--git" in sys.argv or "--git-only" in sys.argv:
        audit_git(private_values())
