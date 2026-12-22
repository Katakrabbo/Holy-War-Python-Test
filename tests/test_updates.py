import hashlib
import io
import json
from unittest.mock import Mock

import pytest

from holywar import updates


def release():
    name = "HolyWar-Setup-0.0.10.exe"
    return dict(tag_name="v0.0.10", draft=False, prerelease=False, assets=[dict(
        name=name, size=3, digest="sha256:" + hashlib.sha256(b"exe").hexdigest(),
        browser_download_url=f"https://github.com/{updates.REPO}/releases/download/v0.0.10/{name}",
    )])


def test_select_release():
    data = release()
    assert updates.select_asset(data, "0.0.9")
    for current in ("0.0.10", "0.1.0", "1.0.0"):
        assert not updates.select_asset(data, current)
    for flag in ("draft", "prerelease"):
        assert not updates.select_asset(dict(data, **{flag: True}), "0.0.1")
    for key in ("digest", "browser_download_url", "name"):
        invalid = release()
        invalid["assets"][0][key] = "invalid"
        assert not updates.select_asset(invalid, "0.0.1")
    with pytest.raises(ValueError):
        updates.select_asset(dict(data, tag_name="v../bad"), "0.0.1")


@pytest.mark.parametrize("payload", [b"exe", b"bad", b"xx", b"xxxx", None])
def test_mandatory_update_before_start(tmp_path, monkeypatch, payload):
    responses = iter([json.dumps(release()).encode(), payload])

    def fetch(*args, **kwargs):
        result = next(responses)
        if result is None:
            raise TimeoutError
        return io.BytesIO(result)

    launch = Mock()
    monkeypatch.setattr(updates, "urlopen", fetch)
    monkeypatch.setattr(updates.subprocess, "Popen", launch)
    path = tmp_path / "version.txt"
    path.write_text("0.0.1")
    worker = updates.DesktopUpdater(path, tmp_path)
    monkeypatch.setattr(updates, "_ask", lambda message, retry=False: not retry)
    assert not worker.allow_start()
    assert launch.call_count == int(payload == b"exe")
    assert worker.minimum.read_text() == "0.0.10"
    monkeypatch.setattr(updates, "latest_release", Mock(side_effect=TimeoutError))
    assert not updates.DesktopUpdater(path, tmp_path).allow_start()
    assert launch.call_count == int(payload == b"exe")


def test_offline_start_and_notes(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.10")
    monkeypatch.setattr(updates, "latest_release", Mock(side_effect=TimeoutError))
    updater = updates.DesktopUpdater(path, tmp_path)
    assert updater.allow_start() and not updater.online
    monkeypatch.setattr(updates, "latest_release", lambda: dict(release(), body="Novita"))
    assert updater.allow_start() and updater.online
    assert updater.notes == "Novita"


def test_refusal_and_missing_setup_block_even_after_deletion(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.2")
    response = Mock(side_effect=[None, release(), dict(release(), assets=[]), None])
    monkeypatch.setattr(updates, "latest_release", response)
    monkeypatch.setattr(updates, "_ask", Mock(return_value=False))
    assert updates.DesktopUpdater(path, tmp_path).allow_start()
    for _ in range(3):
        assert not updates.DesktopUpdater(path, tmp_path).allow_start()


def test_empty_release_list(monkeypatch):
    error = updates.HTTPError("url", 404, "Not Found", {}, None)
    monkeypatch.setattr(updates, "_get_json", Mock(side_effect=[error, []]))
    assert updates.latest_release() is None


def test_offline_disables_eos():
    from holywar.multiplayer.service import MultiplayerService, BridgeError

    service = MultiplayerService(None)
    service.online_enabled = False
    with pytest.raises(BridgeError):
        service._ensure_online("Tester")
