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
def test_install_only_verified_update_on_exit(tmp_path, monkeypatch, payload):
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
    worker.run()
    launch.assert_not_called()
    worker.install_on_exit()
    assert launch.call_count == int(payload == b"exe")
    if payload == b"exe":
        worker.ready[0].write_bytes(b"bad")
        worker.install_on_exit()
        launch.assert_called_once()
