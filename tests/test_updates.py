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


def test_update_keeps_custom_game_directory(tmp_path, monkeypatch):
    executable = updates.Path("D:/Giochi e città/Holy War/HolyWar.exe")
    monkeypatch.setattr(updates.sys, "executable", str(executable))
    launch = Mock()
    monkeypatch.setattr(updates.subprocess, "Popen", launch)
    version_file = tmp_path / "version.txt"
    version_file.write_text("0.0.7")
    worker = updates.DesktopUpdater(version_file, tmp_path)
    worker.cache.mkdir()
    asset = updates.select_asset(release(), worker.current)
    (worker.cache / asset[0]).write_bytes(b"exe")
    worker.install(asset)
    assert f"/DIR={executable.parent}" in launch.call_args.args[0]


def test_offline_blocks_until_successful_retry(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.10")
    monkeypatch.setattr(updates, "latest_release", Mock(side_effect=TimeoutError))
    updater = updates.DesktopUpdater(path, tmp_path)
    monkeypatch.setattr(updates, "_ask", Mock(return_value=False))
    assert not updater.allow_start() and not updater.online
    monkeypatch.setattr(updates, "_ask", Mock(side_effect=[True]))
    monkeypatch.setattr(updates, "latest_release", Mock(side_effect=[TimeoutError, dict(release(), body="Novita")]))
    assert updater.allow_start() and updater.online
    assert updater.notes == "Novita"


def test_refusal_and_missing_setup_block_even_after_deletion(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.2")
    response = Mock(side_effect=[None, release(), dict(release(), assets=[]), None])
    monkeypatch.setattr(updates, "latest_release", response)
    monkeypatch.setattr(updates, "_ask", Mock(return_value=False))
    for _ in range(4):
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

def test_required_update_preserves_github_error(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.4")
    worker = updates.DesktopUpdater(path, tmp_path)
    worker.cache.mkdir()
    worker.minimum.write_text("0.0.5")
    error = updates.HTTPError("url", 403, "rate limit exceeded", {}, None)
    monkeypatch.setattr(updates, "latest_release", Mock(side_effect=error))
    ask = Mock(return_value=False)
    monkeypatch.setattr(updates, "_ask", ask)
    assert not worker.allow_start()
    assert "HTTP 403" in ask.call_args.args[0]
    assert "rate limit exceeded" in (worker.cache / "error.log").read_text()


def test_manual_download_opens_official_page(monkeypatch):
    import ctypes

    windows = Mock()
    windows.user32.MessageBoxW.return_value = 7
    monkeypatch.setattr(ctypes, "windll", windows, raising=False)
    browser = Mock()
    monkeypatch.setattr(updates.webbrowser, "open", browser)
    assert not updates._ask("error", retry=True)
    browser.assert_called_once_with(f"https://github.com/{updates.REPO}/releases/latest")


def test_update_tls_without_system_roots(monkeypatch):
    context = updates.ssl.SSLContext(updates.ssl.PROTOCOL_TLS_CLIENT)
    assert not context.get_ca_certs()
    monkeypatch.setattr(updates.ssl, "create_default_context", lambda: context)
    fetch = Mock()
    monkeypatch.setattr(updates, "urlopen", fetch)
    updates._open_update(updates.LATEST, 6)
    used = fetch.call_args.kwargs["context"]
    assert used.get_ca_certs()
    assert used.check_hostname and used.verify_mode == updates.ssl.CERT_REQUIRED


def test_certificate_failure_blocks_install(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.4")
    monkeypatch.setattr(updates, "latest_release", release)
    error = updates.URLError(updates.ssl.SSLCertVerificationError("unknown issuer"))
    monkeypatch.setattr(updates, "urlopen", Mock(side_effect=error))
    ask = Mock(side_effect=[True, False])
    monkeypatch.setattr(updates, "_ask", ask)
    launch = Mock()
    monkeypatch.setattr(updates.subprocess, "Popen", launch)
    assert not updates.DesktopUpdater(path, tmp_path).allow_start()
    assert "Certificato HTTPS" in ask.call_args.args[0]
    launch.assert_not_called()


def test_missing_certificates_block_first_start(tmp_path, monkeypatch):
    path = tmp_path / "version.txt"
    path.write_text("0.0.6")
    monkeypatch.setattr(updates.certifi, "contents", Mock(side_effect=FileNotFoundError("cacert.pem")))
    monkeypatch.setattr(updates, "_ask", Mock(return_value=False))
    updater = updates.DesktopUpdater(path, tmp_path)
    assert not updater.allow_start()
    log = (updater.cache / "error.log").read_text(encoding="utf8")
    assert "Controllo della versione" in log and "cacert.pem" in log


@pytest.mark.parametrize("current,minimum", [
    ("0.0.11", None),
    ("0.0.11", "0.0.9"),
    ("0.0.10", "0.0.11"),
])
def test_unpublished_versions_and_rollbacks_block_start(tmp_path, monkeypatch, current, minimum):
    path = tmp_path / "version.txt"
    path.write_text(current)
    worker = updates.DesktopUpdater(path, tmp_path)
    if minimum:
        worker.cache.mkdir()
        worker.minimum.write_text(minimum)
    monkeypatch.setattr(updates, "latest_release", release)
    monkeypatch.setattr(updates, "_ask", Mock(return_value=False))
    assert not worker.allow_start()
    assert not worker.online
