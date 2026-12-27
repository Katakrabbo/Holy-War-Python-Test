import io
import json
import sys
from unittest.mock import MagicMock, Mock

from holywar import web


def test_window_mode(monkeypatch, tmp_path):
    view = MagicMock()
    monkeypatch.setitem(sys.modules, "webview", view)
    monkeypatch.setattr(web, "local_appdata_dir", lambda: tmp_path)
    web._open_desktop_window("http://localhost/", fullscreen=False)
    args = view.create_window.call_args.kwargs
    assert args["fullscreen"] is False and args["resizable"]
    api = args["js_api"]
    assert api.set_fullscreen(True)
    assert api.set_fullscreen(True)
    assert not api.set_fullscreen(False)
    assert view.create_window.return_value.toggle_fullscreen.call_count == 2


def test_save_display_mode(monkeypatch, tmp_path):
    monkeypatch.setattr(web, "available_premade_decks", lambda: [])
    handler = Mock(path="/api/options", user_settings={}, user_settings_path=tmp_path / "options.json")
    for payload in ({"fullscreen": False}, {"username": "Tester"}):
        data = json.dumps(payload).encode()
        handler.headers = {"Content-Length": str(len(data))}
        handler.rfile = io.BytesIO(data)
        web.HolyWarRequestHandler.do_POST(handler)
        assert json.loads(handler.user_settings_path.read_text())["fullscreen"] is False
