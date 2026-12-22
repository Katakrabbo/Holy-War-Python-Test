"""Prepare the dedicated EOS game client. Never copy the development settings."""
import getpass
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "multiplayer/eos.settings.json"
PUBLIC = ROOT / "multiplayer/eos.public.json"
IDS = ("productId", "sandboxId", "deploymentId")
FIELDS = (*IDS, "clientId", "clientSecret")


def validate(data, dev):
    if set(data) != set(FIELDS):
        raise ValueError("Campi EOS mancanti o inattesi")
    for key in (*IDS, "clientId"):
        if not isinstance(data[key], str) or not re.fullmatch(r"[a-zA-Z0-9._~-]{16,128}", data[key]):
            raise ValueError(f"{key} non valido. Ricopia il valore dal portale Epic.")
    secret = data["clientSecret"]
    if not secret:
        raise ValueError("Client Secret vuoto. Incollalo anche se il terminale non mostra i caratteri.")
    if not isinstance(secret, str) or not re.fullmatch(r"[a-zA-Z0-9._~+/-]{16,128}={0,2}", secret):
        raise ValueError("Client Secret non valido. Usa Copia nel portale Epic e incolla senza virgolette.")
    if any(data[k] != dev[k] for k in IDS):
        raise ValueError("Deployment diverso da quello configurato")
    for key in ("clientId", "clientSecret"):
        if not dev.get(key) or any(dev[key] in v for v in data.values()):
            raise ValueError("Il client pubblico deve essere distinto da quello di sviluppo")
    if dev.get("encryptionKey") and any(dev["encryptionKey"] in v for v in data.values()):
        raise ValueError("Chiave privata non ammessa")
    return (json.dumps(data, sort_keys=True) + "\n").encode()


def read_dev():
    return json.loads(DEV.read_text(encoding="utf-8-sig"))


def public_bytes():
    if not PUBLIC.is_file():
        raise ValueError("Prima esegui .\\.venv\\Scripts\\python.exe scripts\\public_eos.py")
    return validate(json.loads(PUBLIC.read_bytes()), read_dev())


if __name__ == "__main__":
    dev = read_dev()
    print("Crea un nuovo client EOS di gioco per lo stesso deployment.")
    print("Client ID e Secret saranno leggibili nel setup pubblico.")
    print("Verifica nel portale Epic: User required, solo lobby e P2P, mai Trusted Server.")
    if input("Scrivi CLIENT PUBBLICO per confermare la policy: ").strip() != "CLIENT PUBBLICO":
        raise SystemExit("Annullato")
    data = {k: dev[k] for k in IDS}
    data["clientId"] = input("Nuovo Client ID: ").strip()
    data["clientSecret"] = getpass.getpass("Nuovo Client Secret: ").strip()
    try:
        payload = validate(data, dev)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    PUBLIC.write_bytes(payload)
    print("Configurazione salvata. Ricrea il setup per attivarla.")
