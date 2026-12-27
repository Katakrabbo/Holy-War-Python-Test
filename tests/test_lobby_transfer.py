from collections import Counter
from pathlib import Path

import pytest

from holywar.data import deck_builder
from holywar.multiplayer.service import MultiplayerService
from holywar.web import WebGameSession


class Link:
    """Deliver real transport fragments in memory, keeping EOS membership separate."""
    def __init__(self, uid, peers):
        self.uid, self.peers = uid, peers
        self.room = None
        self.closed = self.fail_packet = self.fail_leave = False

    def request(self, op, payload=None, **kwargs):
        if op in ("join_lobby", "create_lobby"):
            assert self.room is None
            self.room = payload.get("lobbyId", "mine")
            return {"lobbyId": self.room, "ownerId": "host" if op == "join_lobby" else self.uid}
        if op == "send_packet":
            if self.fail_packet:
                raise RuntimeError("offline peer")
            peer = self.peers.get(payload["remoteUserId"])
            if peer:
                peer._handle_bridge_event({"type": "packet_received", "payload": {
                    "senderId": self.uid, "data": payload["data"]}})
        elif op == "leave_lobby":
            if self.fail_leave:
                raise TimeoutError
            self.room = None
        else:
            assert op == "update_lobby"
        return {}

    def close(self):
        self.closed = True


def client(uid, peers):
    service = MultiplayerService(WebGameSession(Path("holywar/data/cards.json"), autoload=False))
    service.bridge = Link(uid, peers)
    service.user_id = uid
    peers[uid] = service
    return service


def test_leave_even_if_peer_unreachable_then_join_and_create():
    guest = client("guest", {})
    guest.join({"lobby_id": "first"})
    guest.members = ["host", "guest"]
    guest.bridge.fail_packet = True
    guest.leave()
    assert guest.bridge.room is None
    guest.bridge.fail_packet = False
    guest.join({"lobby_id": "second"})
    guest._handle_bridge_event({"type": "lobby_updated", "payload": {"lobbyId": "first", "members": []}})
    assert guest.lobby_id == "second" and guest.phase == "authenticating"
    guest.leave()
    assert guest.host({"room_name": "New"})["is_host"]


def test_failed_leave_discards_bridge_and_failed_hello_rolls_back():
    guest = client("guest", {})
    bridge = guest.bridge
    bridge.fail_packet = True
    with pytest.raises(RuntimeError):
        guest.join({"lobby_id": "first"})
    assert not guest.active and bridge.room is None
    bridge.fail_packet = False
    guest.join({"lobby_id": "second"})
    bridge.fail_leave = True
    guest.leave()
    assert bridge.closed and guest.bridge is None and not guest.active


@pytest.mark.parametrize("guest_id", ["shared", "only-on-guest"])
def test_guest_deck_transfer_and_rematch(monkeypatch, guest_id):
    peers = {}
    host, guest = client("host", peers), client("guest", peers)
    host.host({"room_name": "New", "player_name": "Host"})
    guest.join({"lobby_id": host.lobby_id, "player_name": "Guest"})
    guest.members = ["host", "guest"]
    host.room_action({"action": "select_role", "role": "player1"})
    guest.room_action({"action": "select_role", "role": "player2"})
    host.room_action({"action": "proceed"})
    a, b = deck_builder.runtime_premade_decks()[:2]
    monkeypatch.setattr(deck_builder, "_RUNTIME_PREMADE_DECKS", {"shared": a})
    host.room_action({"action": "select_deck", "deck": "shared"})
    with pytest.raises(ValueError):
        host._apply_room_action("guest", "select_deck", {"composition": {
            "religion": b["religion"], "cards": [{"name": "Sif", "qty": 99}]}})
    assert not host.profiles["guest"]["ready"]
    with monkeypatch.context() as local:
        local.setattr("holywar.multiplayer.service.get_runtime_premade", lambda uid: b if uid == guest_id else None)
        guest.room_action({"action": "select_deck", "deck": guest_id})
    assert guest.profiles["guest"]["ready"]
    assert "deck" not in guest.profiles["guest"]
    assert deck_builder._RUNTIME_PREMADE_DECKS == {"shared": a}
    for rematch in (False, True):
        host._start_match(rematch=rematch)
        assert guest.remote_snapshot["game"]["viewer_index"] == 1
        for seat, deck in enumerate((a, b)):
            actual = Counter(c.definition.name for c in host.session.engine.state.instances.values() if c.owner == seat)
            assert actual == Counter(dict(deck["cards"]))
    guest.leave()
    assert host.phase == "waiting" and "guest" not in host.profiles
    assert not host.profiles["host"]["ready"]


def test_player_collection_on_demand_with_reversed_seats():
    peers = {}
    host, guest = client("host", peers), client("guest", peers)
    rows = [[1700000000000 + i, 50+i, 60+i] for i in range(110)]
    host.host({"room_name": "New", "player_name": "Host", "elo": 410, "peak": 601,
               "medals": [1, 2, 4, 6], "badges": [1, 2], "history": rows, "reached": 1700000001234})
    guest.join({"lobby_id": host.lobby_id, "player_name": "Guest", "elo": 130, "peak": 230,
                "medals": [3, 5, 5, 38, 60], "history": [[1700000000010, 160, 130]]})
    host.room_action({"action": "select_role", "role": "player2"})
    guest.room_action({"action": "select_role", "role": "player1"})
    host.room_action({"action": "proceed"})
    deck = deck_builder.runtime_premade_decks()[0]["id"]
    for service in (host, guest):
        service.room_action({"action": "select_deck", "deck": deck})
    host.room_action({"action": "start"})
    with pytest.raises(ValueError):
        host.room_action({"action": "start"})
    watcher = client("watcher", peers)
    watcher.join({"lobby_id": host.lobby_id, "player_name": "Watcher"})
    assert watcher.player_role == "spectator" and watcher.snapshot()["game"]["spectator"]
    watcher.leave()
    for service in (host, guest):
        players = service.snapshot()["game"]["players"]
        assert [(p["elo"], p["peak"]) for p in sorted(players, key=lambda p:p["index"])] == [(130,230),(410,601)]
        assert all("history" not in p and "medals" not in p for p in players)
    first = guest.player_profile({"seat": 1})
    assert first["badges"] == [1, 2] and first["medals"] == [1, 2, 4, 6]
    assert first["history"] == rows[:100] and first["more"]
    assert first["reached"] == 1700000001234
    last = guest.player_profile({"seat": 1, "offset": 100})
    assert last["history"] == rows[100:] and not last["more"]
    assert host.player_profile({"seat": 0})["medals"] == [3, 5, 38]
    guest.update_profile({"lobby_id": guest.lobby_id, "medals": [3, 5, 8], "history": rows})
    assert host.player_profile({"seat": 0})["medals"] == [3, 5, 8]
    guest.leave()
    with pytest.raises(ValueError):
        host.player_profile({"seat": 0})


@pytest.mark.parametrize("recovery", ["membership", "timer"])
def test_unseated_host_recovers_missing_hello_and_keeps_guest_seat(recovery):
    peers = {}
    host, guest = client("host", peers), client("guest", peers)
    host.host({"room_name": "New", "player_name": "Host", "elo": 130, "peak": 250,
               "badges": [1, 2, 3], "avatar": 4, "currentReached": 1700000000000})
    # Delay the transport until after the first packet.
    del peers["host"]
    assert guest.join({"lobby_id": host.lobby_id, "player_name": "Guest"})["phase"] == "authenticating"
    hello = guest._hello
    peers["host"] = host
    if recovery == "membership":
        host._handle_bridge_event({"type": "lobby_updated", "payload": {"members": ["guest", "host"]}})
    else:
        guest._hello_sent -= 3
    status = guest.status()
    assert status["phase"] == "waiting" and guest._hello is None
    profile = next(p for p in status["participants"] if p["is_host"])
    assert profile["role"] is None and profile["badges"] == [1, 2, 3]
    assert profile["currentReached"] == 1700000000000 and profile["avatar"] == 4
    assert (profile["elo"], profile["peak"]) == (130, 250)
    assert host._last_listing["playerRanks"] == "130,250|0,0"
    guest.room_action({"action": "select_role", "role": "player1"})
    host._handle_message("guest", hello)
    assert guest.status()["player_role"] == "player1"
    with pytest.raises(ValueError):
        host.room_action({"action": "select_role", "role": "player1"})
    host.room_action({"action": "select_role", "role": "player2"})
    host.room_action({"action": "proceed"})
    assert guest.phase == "deck_select"


def test_join_timeout_password_and_unconfirmed_members():
    peers = {}
    guest = client("guest", peers)
    guest.join({"lobby_id": "mine"})
    guest._hello_start -= 21
    assert guest.status()["phase"] == "rejected"
    guest.leave()
    host = client("host", peers)
    host.host({"room_name": "New", "player_name": "Host", "password": "test"})
    guest.join({"lobby_id": host.lobby_id, "player_name": "Guest", "password": "wrong"})
    host.members.append("guest")
    host.room_action({"action": "select_role", "role": "player2"})
    assert guest.phase == "rejected" and not guest.profiles
    guest.leave()
    guest.join({"lobby_id": host.lobby_id, "player_name": "Guest", "password": "test"})
    assert guest.phase == "waiting"
    guest._handle_message("third", {"kind": "room_state", "room": {"phase": "playing", "participants": [{"id":"guest"}]}})
    assert guest.phase == "waiting"
    host.leave()
    assert guest.phase == "return_browser"


@pytest.mark.parametrize("repeat", [False, True])
def test_host_after_leave_renews_expired_login_once(monkeypatch, repeat):
    from holywar.multiplayer.bridge import BridgeError

    game = client("host", {})
    game.host({"room_name": "First"})
    game.leave()
    stale = game.bridge
    fresh = Link("host", {})
    attempts = []

    def expire(op, payload=None, **kwargs):
        if op == "create_lobby":
            attempts.append(payload)
            raise BridgeError("Errore EOS durante creazione lobby: InvalidAuth (4).")
        assert op == "leave_lobby"

    def reconnect(name):
        assert stale.closed and game.bridge is None
        assert name == "Ada"
        game.bridge, game.user_id = fresh, "host"

    stale.request = expire
    monkeypatch.setattr(game, "_ensure_online", lambda name: reconnect(name) if game.bridge is None else None)
    request = {"room_name": "Second", "player_name": "Ada", "password": "test"}
    if repeat:
        fresh.request = expire
        with pytest.raises(BridgeError, match="InvalidAuth"):
            game.host(request)
        assert len(attempts) == 2 and not game.active
    else:
        assert game.host(request)["is_host"]
        assert game.room_name == "Second" and game.password_protected
        assert fresh.room == "mine" and len(attempts) == 1


@pytest.mark.parametrize("disabled_seat", [0, 1])
@pytest.mark.parametrize("decline", ["chain_pass", "set_chain"])
def test_online_chain_off_removes_pending_priority_for_both_clients(disabled_seat, decline):
    peers = {}
    host, guest = client("host", peers), client("guest", peers)
    host.host({"room_name": "Chain", "player_name": "Host"})
    guest.join({"lobby_id": host.lobby_id, "player_name": "Guest"})
    guest.members = ["host", "guest"]
    host.room_action({"action": "select_role", "role": "player1"})
    guest.room_action({"action": "select_role", "role": "player2"})
    session = host.session
    session.start_test_game({"mode": "local", "initial_draw": False, "active_player": disabled_seat,
                             "players": [{"hand":["Preghiera","Barriera Magica"], "sin":10, "deck":["Sif"]}
                                         for _ in range(2)]})
    session.mode = "online"
    host.phase = "playing"
    host._broadcast_state(start=True)
    responder, caster = (host, guest) if disabled_seat == 0 else (guest, host)
    player, enemy = session.engine.state.players[disabled_seat], session.engine.state.players[1-disabled_seat]
    assert caster.snapshot()["game"]["players"][0]["hand"][0]["manual_quick"]
    assert caster.request("action", {"type":"play", "uid":enemy.hand[0]})["ok"]
    assert responder.snapshot()["game"]["chain"]["quick_cards"] == [player.hand[1]]
    assert caster.snapshot()["game"]["chain"]["quick_cards"] == []
    assert enemy.sin == 10
    assert responder.request("action", {"type":decline, "enabled":False})["ok"]
    for peer in (host, guest):
        assert not peer.snapshot()["game"]["chain"]["active"]
    assert enemy.sin == 5
    assert responder.snapshot()["game"]["chain"]["enabled"] == (decline == "chain_pass")
    assert caster.snapshot()["game"]["chain"]["enabled"]
