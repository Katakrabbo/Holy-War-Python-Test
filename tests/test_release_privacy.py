import sys

import pytest

from holywar.multiplayer.bridge import BridgeError, discover_bridge
from scripts.check_release import audit


def test_installed_config_is_separate(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "HolyWar.exe"))
    monkeypatch.delenv("HOLYWAR_EOS_SETTINGS", raising=False)
    monkeypatch.delenv("HOLYWAR_MULTIPLAYER_BRIDGE", raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    bridge = tmp_path / "multiplayer"
    bridge.mkdir()
    (bridge / "HolyWar.Multiplayer.Bridge.exe").touch()
    (bridge / "eos.settings.json").touch()
    with pytest.raises(BridgeError):
        discover_bridge()
    config = tmp_path / "local/HolyWar/multiplayer/eos.settings.json"
    config.parent.mkdir(parents=True)
    config.touch()
    assert discover_bridge()[1] == config
    public = bridge / "eos.public.json"
    public.touch()
    config.unlink()
    assert discover_bridge()[1] == public


def test_release_guard(tmp_path):
    tmp_path = tmp_path / 'package'
    tmp_path.mkdir()
    setup = tmp_path / "game.js"
    setup.write_bytes(b"game")
    audit(tmp_path, [setup.name], [])
    for content in [b"private-value", b"ghp_" + b"x"*36, b"clientSecret=" + b'"abcdefgh"']:
        setup.write_bytes(content)
        with pytest.raises(ValueError):
            audit(tmp_path, [setup.name], [b"private-value"])
    setup.write_bytes(b"game")
    (tmp_path / "eos.settings.json").touch()
    with pytest.raises(ValueError):
        audit(tmp_path, [setup.name, "eos.settings.json"], [])
    with pytest.raises(ValueError):
        audit(tmp_path, [setup.name], [])

def test_public_client_is_dedicated(tmp_path):
    from scripts.public_eos import validate

    dev = {key: key * 4 for key in ("productId", "sandboxId", "deploymentId", "clientId", "clientSecret")}
    game = dict(dev, clientId="a"*32, clientSecret="x"*43)
    for invalid in [dev, dict(game, clientSecret=dev["clientSecret"]),
                    dict(game, clientId=dev["clientId"]), dict(game, encryptionKey="x"*64)]:
        with pytest.raises(ValueError):
            validate(invalid, dev)
    public = validate(game, dev)
    folder = tmp_path / "dist"
    path = folder / "multiplayer/eos.public.json"
    path.parent.mkdir(parents=True)
    path.write_bytes(public)
    audit(folder, [], [dev["clientSecret"].encode()], public)
    path.write_bytes(public + b" ")
    with pytest.raises(ValueError):
        audit(folder, [], [], public)


def test_eos_secret_symbols_and_errors():
    from scripts.public_eos import validate

    dev = {key: key * 4 for key in ("productId", "sandboxId", "deploymentId", "clientId", "clientSecret")}
    game = dict(dev, clientId="a"*32, clientSecret="ab+/"*10 + "xy==")
    assert game["clientSecret"].encode() in validate(game, dev)
    for invalid in ("", "x"*20 + " ", "x"*20 + "\n"):
        with pytest.raises(ValueError, match="Client Secret") as err:
            validate(dict(game, clientSecret=invalid), dev)
        assert "x"*20 not in str(err.value)
