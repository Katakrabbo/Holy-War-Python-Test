from __future__ import annotations

import base64
import json
import queue
import threading
import time
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

from holywar.data.deck_builder import CANONICAL_RELIGIONS, available_religions, get_runtime_premade, validate_deck_cards
from holywar.multiplayer.rating import LADDER, rating_change
from holywar.multiplayer.bridge import BridgeClient, BridgeError


MEDAL_COUNT = 31 + 7 + len(CANONICAL_RELIGIONS) + 11
PLAYER_ROLES = {"player1": 0, "player2": 1}


@dataclass
class _PendingReply:
    peer: str
    profile: bool
    event: threading.Event = field(default_factory=threading.Event)
    result: dict[str, Any] | None = None


class MultiplayerService:
    """Public EOS room browser and host-authoritative match coordinator."""

    _CHUNK_SIZE = 760

    def __init__(self, session: Any) -> None:
        self.match_ratings = [0, 0]
        self.finished_at: int | None = None
        self.online_enabled = True
        self.session = session
        self.lock = threading.RLock()
        self.bridge: BridgeClient | None = None
        self.worker: threading.Thread | None = None
        self.user_id: str | None = None
        self.lobby_id: str | None = None
        self.owner_id: str | None = None
        self.role: str | None = None
        self.player_role: str | None = None
        self.phase = "offline"
        self.message = "Multiplayer non connesso."
        self.members: list[str] = []
        self.local_profile: dict[str, Any] = {}
        self.profiles: dict[str, dict[str, Any]] = {}
        self.room_name = ""
        self._last_listing = None
        self._hello = None
        self._password = ""
        self.password_protected = False
        self.remote_snapshot: dict[str, Any] | None = None
        self.rematch_votes: dict[str, bool] = {}
        self._fragments: dict[tuple[str, str], dict[str, Any]] = {}
        self._pending: dict[str, _PendingReply] = {}

    @property
    def active(self) -> bool:
        return self.role in {"host", "guest"} and self.lobby_id is not None

    def _ensure_online(self, display_name: str) -> None:
        if not self.online_enabled:
            raise BridgeError("Versione non verificata. Riapri il gioco con una connessione attiva.")
        if self.bridge is not None:
            return
        bridge = BridgeClient()
        try:
            bridge.request("initialize")
            login = dict(bridge.request("login", {"displayName": display_name}) or {})
        except Exception:
            bridge.close()
            raise
        self.bridge = bridge
        self.user_id = str(login.get("userId") or "")
        if not self.user_id:
            bridge.close()
            self.bridge = None
            raise BridgeError("EOS non ha restituito l'identita del giocatore.")
        self.worker = threading.Thread(target=self._event_loop, args=(bridge,), name="holywar-multiplayer", daemon=True)
        self.worker.start()

    @staticmethod
    def _cosmetics(payload: dict[str, Any]) -> dict[str, Any]:
        rating = payload.get("elo", 0)
        rating = rating if type(rating) is int and rating >= 0 else 0
        peak = payload.get("peak")
        reached = payload.get("reached")
        current = payload.get("currentReached")
        avatar = payload.get("avatar")
        badges = payload.get("badges")
        ids = badges if isinstance(badges, list) else []
        ids = list(dict.fromkeys(i for i in ids if type(i) is int and 0 <= i < MEDAL_COUNT))[:3]
        records = payload.get("medalRecords", payload.get("badgeRecords"))
        records = records if isinstance(records, dict) else {}
        return {
            "elo": rating,
            "peak": max(peak, rating) if type(peak) is int else rating,
            "reached": reached if type(reached) is int and 0 < reached < 8640000000000000 else None,
            "currentReached": current if type(current) is int and 0 < current < 8640000000000000 else None,
            "avatar": avatar if type(avatar) is int and 0 <= avatar < 33 else 0,
            "badges": ids,
            "badgeRecords": {str(i): records[str(i)] for i in ids
                             if type(records.get(str(i))) is int and 0 <= records[str(i)] < 2**53},
        }

    @staticmethod
    def _collection(payload: dict[str, Any]) -> dict:
        medals = payload.get("medals")
        history = payload.get("history")
        records = payload.get("medalRecords")
        records = records if isinstance(records, dict) else {}
        return {
            "medalRecords": {str(i): records[str(i)] for i in range(MEDAL_COUNT)
                             if isinstance(medals, list) and i in medals
                             and type(records.get(str(i))) is int and 0 <= records[str(i)] < 2**53},
            "medals": list(dict.fromkeys(i for i in medals if type(i) is int and 0 <= i < MEDAL_COUNT))
            if isinstance(medals, list) else [],
            "history": [row for row in history if isinstance(row, list) and len(row) == 3
                        and all(type(v) is int and v >= 0 for v in row) and row[0] < 8640000000000000]
            if isinstance(history, list) else [],
        }

    def update_profile(self, payload: dict) -> dict:
        with self.lock:
            if self.active and payload.get("lobby_id") == self.lobby_id:
                self.local_profile.update(self._collection(payload))
                self.local_profile.update(self._cosmetics(payload))
            return {"ok": True}

    def _profile_page(self, offset: int) -> dict:
        # Keep each answer well below the transport fragment limit.
        data = self.local_profile
        history = data.get("history", [])
        rows = history[offset:offset+100]
        return {"ok": True, **self._cosmetics(data), "medals": data.get("medals", []),
                "medalRecords": data.get("medalRecords", {}),
                "history": rows, "more": offset+len(rows) < len(history)}

    def player_profile(self, payload: dict) -> dict:
        seat, offset = payload.get("seat"), payload.get("offset", 0)
        if type(seat) is not int or seat not in (0, 1) or type(offset) is not int or offset < 0:
            raise ValueError("Profilo non valido.")
        with self.lock:
            peer = next((uid for uid, p in self.profiles.items() if PLAYER_ROLES.get(p.get("role")) == seat), None)
            if not self.active or not peer or self.phase not in {"playing", "rematch"}:
                raise ValueError("Giocatore non disponibile.")
            if peer == self.user_id:
                return self._profile_page(offset)
        return self._remote_call("profile_request", {"offset": offset}, peer)

    @classmethod
    def _profile(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            **cls._cosmetics(payload),
            "name": str(payload.get("player_name") or "Pellegrino").replace("|", " ").strip()[:28] or "Pellegrino",
            "deck": str(payload.get("player_deck") or "").strip(),
            "chain_enabled": bool(payload.get("chain_enabled", True)),
            "chain_auto": bool(payload.get("chain_auto", False)),
        }

    def _lobby_request(self, display_name: str, operation: str, payload=None, **kwargs):
        # Called under self.lock before entering a room. A live bridge can
        # outlast its EOS login while the player is editing a deck.
        assert self.bridge is not None
        try:
            return self.bridge.request(operation, payload, **kwargs)
        except BridgeError as exc:
            if "InvalidAuth (4)" not in str(exc):
                raise
        stale = self.bridge
        if operation != "find_lobbies":
            # Creation/join may have succeeded before a metadata call failed.
            self.leave()
        if self.bridge is stale:
            self.bridge = None
            self.user_id = None
            stale.close()
        self._ensure_online(display_name)
        assert self.bridge is not None
        return self.bridge.request(operation, payload, **kwargs)

    def find_lobbies(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            profile = self._profile(payload)
            self._ensure_online(profile["name"])
            if self.active:
                return {"ok": True, "rooms": []}
            assert self.bridge is not None
            result = dict(self._lobby_request(profile["name"], "find_lobbies", timeout=30) or {})
            return {"ok": True, "rooms": list(result.get("rooms", []))}

    def host(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            if self.active:
                raise ValueError("Esci prima dalla stanza corrente.")
            profile = self._profile(payload)
            room_name = str(payload.get("room_name") or "").strip()[:40]
            if not room_name:
                raise ValueError("Inserisci il nome della stanza.")
            password = str(payload.get("password") or "")[:64]
            self._ensure_online(profile["name"])
            assert self.bridge is not None
            try:
                created = dict(self._lobby_request(profile["name"], "create_lobby", {
                    "roomName": room_name,
                    "passwordProtected": bool(password),
                    "playerNames": profile["name"],
                    "playerRanks": self._listing_ranks([profile]),
                }) or {})
            except Exception:
                # The SDK may have joined before a later step failed.
                self.leave()
                raise
            self.lobby_id = str(created.get("lobbyId") or "")
            self.owner_id = str(created.get("ownerId") or self.user_id)
            self.role, self.player_role, self.phase = "host", None, "waiting"
            self.message = "Stanza creata. Scegli il tuo posto."
            self.members = [self.user_id] if self.user_id else []
            self.local_profile, self.room_name = {**profile, **self._collection(payload)}, room_name
            self._password, self.password_protected = password, bool(password)
            self.remote_snapshot = None
            self.rematch_votes.clear()
            self.profiles = {
                self.user_id: {
                    **self._cosmetics(profile),
                    "name": profile["name"],
                    "role": None,
                    "deck": "",
                    "ready": False,
                    "chain_enabled": bool(profile.get("chain_enabled", True)),
                    "chain_auto": bool(profile.get("chain_auto", False)),
                }
            } if self.user_id else {}
            return self.status()

    def join(self, payload: dict[str, Any]) -> dict[str, Any]:
        lobby_id = str(payload.get("lobby_id") or "").strip()
        if not lobby_id:
            raise ValueError("Stanza non specificata.")
        with self.lock:
            if self.active:
                raise ValueError("Esci prima dalla stanza corrente.")
            profile = self._profile(payload)
            self._ensure_online(profile["name"])
            assert self.bridge is not None
            try:
                joined = dict(self._lobby_request(profile["name"], "join_lobby", {"lobbyId": lobby_id}) or {})
                self.lobby_id = str(joined.get("lobbyId") or lobby_id)
                self.owner_id = str(joined.get("ownerId") or "")
                self.role, self.player_role, self.phase = "guest", None, "authenticating"
                self.message = "Accesso alla stanza in corso..."
                self.local_profile = {**profile, **self._collection(payload)}
                self.room_name = str(payload.get("room_name") or "")
                self.password_protected = bool(payload.get("password_protected"))
                self.remote_snapshot = None
                self.rematch_votes.clear()
                if not self.owner_id:
                    bridge_status = dict(self.bridge.request("status") or {})
                    self.owner_id = str(bridge_status.get("ownerId") or "")
                    self.members = [str(item) for item in bridge_status.get("members", [])]
                if not self.owner_id:
                    raise BridgeError("EOS non ha comunicato il proprietario della stanza.")
                if self.owner_id not in self.members:
                    self.members.append(self.owner_id)
                self._hello = {"kind": "hello", "profile": profile, "password": str(payload.get("password") or "")}
                self._hello_start = self._hello_sent = time.monotonic()
                self._send_message(self._hello, self.owner_id)
            except Exception:
                # The SDK may have joined before a later step failed.
                self.leave()
                raise
            return self.status()

    def leave(self) -> dict[str, Any]:
        with self.lock:
            bridge = self.bridge
            if bridge is not None:
                # A disconnected peer must never prevent the EOS leave request.
                for peer in self._peer_ids():
                    try:
                        self._send_message({"kind": "left"}, peer)
                    except Exception:
                        continue
                try:
                    bridge.request("leave_lobby", timeout=20)
                except Exception:
                    # Do not reuse a process that may still hold the previous lobby id.
                    self.bridge = None
                    self.user_id = None
                    bridge.close()
            for pending in self._pending.values():
                pending.result = {"ok": False, "message": "Stanza abbandonata."}
                pending.event.set()
            self._fragments.clear()
            self._hello = self._last_listing = None
            self.room_name = self._password = ""
            self.password_protected = False
            self.local_profile = {}
            self.lobby_id = self.owner_id = self.role = self.player_role = None
            self.phase = "browser"
            self.message = "Seleziona una stanza o creane una nuova."
            self.members, self.profiles = [], {}
            self.remote_snapshot = None
            self.rematch_votes.clear()
        return self.status()

    def _peer_ids(self) -> list[str]:
        return [member for member in self.members if member and member != self.user_id]

    def _retry_join(self):
        if not self._hello or self.phase != "authenticating":
            return
        now = time.monotonic()
        if now - self._hello_start >= 20:
            self._hello = None
            self.phase, self.message = "rejected", "L'host non risponde. Riprova a entrare."
        elif now - self._hello_sent >= 2:
            self._hello_sent = now
            try:
                self._send_message(self._hello, self.owner_id)
            except BridgeError:
                self.message = "Riconnessione con l'host..."

    def status(self) -> dict[str, Any]:
        with self.lock:
            self._retry_join()
            participants = [{
                **self._cosmetics(profile),
                "id": user_id,
                "name": str(profile.get("name") or "Giocatore"),
                "role": profile.get("role"),
                "ready": bool(profile.get("ready")),
                "is_local": user_id == self.user_id,
                "is_host": user_id == self.owner_id,
            } for user_id, profile in self.profiles.items()]
            return {
                "ok": True, "available": self.online_enabled, "connected": self.active,
                "connection_role": self.role, "player_role": self.player_role,
                "is_host": self.user_id is not None and self.user_id == self.owner_id,
                "phase": self.phase, "message": self.message, "room_name": self.room_name,
                "lobby_id": self.lobby_id, "members": len(self.members), "participants": participants,
                "playing": self.phase in {"playing", "rematch"},
                "rematch_required": self.phase == "rematch" and self.player_role in PLAYER_ROLES,
                "rematch_vote": self.rematch_votes.get(self.user_id or ""),
            }

    def room_action(self, payload: dict[str, Any]) -> dict[str, Any]:
        action = str(payload.get("action") or "").strip().lower()
        if action not in {"select_role", "proceed", "select_deck", "start", "rematch"}:
            raise ValueError("Azione stanza non valida.")
        if not self.active:
            raise ValueError("Nessuna stanza attiva.")
        if action == "select_deck":
            deck = get_runtime_premade(str(payload.get("deck") or ""))
            if deck is None:
                raise ValueError("Il mazzo selezionato non è più disponibile. Scegli un altro mazzo.")
            payload = {"action": action, "composition": {
                "religion": deck["religion"],
                "cards": [{"name": name, "qty": qty} for name, qty in deck["cards"]],
            }}
        if self.role == "host":
            with self.lock:
                result = self._apply_room_action(self.user_id or "", action, payload)
                self._broadcast_room()
                return result
        if not self.owner_id:
            raise ValueError("Host della stanza non disponibile.")
        if action == "rematch" and self.user_id:
            self.rematch_votes[self.user_id] = bool(payload.get("accept"))
        result = self._remote_call("room_request", {"action": action, "payload": payload}, self.owner_id)
        if not result.get("ok"):
            raise ValueError(result.get("message") or "Richiesta rifiutata.")
        return result

    def _validated_deck(self, composition: Any) -> dict:
        if not isinstance(composition, dict):
            raise ValueError("Composizione del mazzo assente. Verificate la versione del gioco.")
        religion = composition.get("religion")
        if religion not in available_religions(self.session.cards):
            raise ValueError("Religione del mazzo non riconosciuta.")
        entries = composition.get("cards")
        if not isinstance(entries, list) or any(
            not isinstance(c, dict) or not isinstance(c.get("name"), str) or not c["name"].strip()
            or type(c.get("qty")) is not int or c["qty"] <= 0 for c in entries
        ):
            raise ValueError("Composizione del mazzo non valida.")
        report = validate_deck_cards(self.session.cards, entries)
        if not report["valid"]:
            raise ValueError(" ".join(report["errors"]))
        return {"religion": religion, "name": "Mazzo online", "allow_over_45": True,
                "cards": [(c["name"], c["qty"]) for c in report["cards"]]}

    def _apply_room_action(self, user_id: str, action: str, payload: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            profile = self.profiles.get(user_id)
            if profile is None:
                raise ValueError("Giocatore non riconosciuto nella stanza.")
            if action == "select_role":
                if self.phase != "waiting":
                    raise ValueError("La selezione dei ruoli e chiusa.")
                selected = str(payload.get("role") or "")
                if selected not in {"player1", "player2", "spectator"}:
                    raise ValueError("Ruolo non valido.")
                if selected in PLAYER_ROLES and any(p.get("role") == selected for uid, p in self.profiles.items() if uid != user_id):
                    raise ValueError("Questo posto e gia occupato.")
                occupied = {p.get("role") for uid, p in self.profiles.items() if uid != user_id}
                if selected == "spectator" and not {"player1", "player2"}.issubset(occupied):
                    raise ValueError("Gli spettatori possono entrare dopo l'assegnazione dei due giocatori.")
                profile["role"], profile["ready"] = selected, False
                if user_id == self.user_id:
                    self.player_role = selected
                self.message = "Ruoli aggiornati."
            elif action == "proceed":
                if user_id != self.owner_id:
                    raise ValueError("Solo l'host puo procedere.")
                if self.phase != "waiting" or not self._players_assigned():
                    raise ValueError("Servono Giocatore 1 e Giocatore 2.")
                if any(not item.get("role") for item in self.profiles.values()):
                    raise ValueError("Ogni partecipante deve scegliere un ruolo prima di procedere.")
                self.phase = "deck_select"
                for item in self.profiles.values():
                    item["ready"], item["deck"] = False, ""
                self.message = "Ogni giocatore scelga il proprio mazzo."
            elif action == "select_deck":
                if self.phase != "deck_select" or profile.get("role") not in PLAYER_ROLES:
                    raise ValueError("Non puoi scegliere un mazzo in questo momento.")
                deck = self._validated_deck(payload.get("composition"))
                profile["deck"], profile["ready"] = deck, True
                self.message = "Mazzo confermato."
            elif action == "start":
                if user_id != self.owner_id:
                    raise ValueError("Solo l'host puo avviare la partita.")
                if self.phase != "deck_select":
                    raise ValueError("La fase di scelta dei mazzi non e attiva.")
                self._start_match()
            elif action == "rematch":
                if self.phase != "rematch" or profile.get("role") not in PLAYER_ROLES:
                    raise ValueError("Voto rematch non disponibile.")
                self.rematch_votes[user_id] = bool(payload.get("accept"))
                if not self.rematch_votes[user_id]:
                    self.phase, self.message = "return_browser", "Rematch rifiutato. Ritorno alla lista stanze."
                elif all(self.rematch_votes.get(uid) is True for uid in self._player_ids()):
                    self._start_match(rematch=True)
            return self.status()

    def _players_assigned(self) -> bool:
        return {"player1", "player2"}.issubset({p.get("role") for p in self.profiles.values()})

    def _player_ids(self) -> list[str]:
        by_role = {str(p.get("role")): uid for uid, p in self.profiles.items() if p.get("role") in PLAYER_ROLES}
        return [by_role[role] for role in ("player1", "player2") if role in by_role]

    def _start_match(self, *, rematch: bool = False) -> None:
        players = self._player_ids()
        if len(players) != 2 or any(not self.profiles[uid].get("deck") for uid in players):
            raise ValueError("Entrambi i giocatori devono confermare il mazzo.")
        first, second = (self.profiles[uid] for uid in players)
        if rematch:
            last = self._snapshot_for_role("player1").get("game") or {}
            for p in last.get("players", []):
                if "rating" in p:
                    profile = self.profiles[players[p["index"]]]
                    before = profile["elo"]
                    profile["elo"] = p["rating"]["after"]
                    if any((before >= r["floor"]) != (profile["elo"] >= r["floor"]) for r in LADDER):
                        profile["currentReached"] = self.finished_at or int(time.time()*1000)
                    if profile["elo"] > profile.get("peak", 0):
                        if any(profile.get("peak", 0) < r["floor"] <= profile["elo"] for r in LADDER):
                            profile["reached"] = self.finished_at or int(time.time()*1000)
                        profile["peak"] = profile["elo"]
        self.finished_at = None
        self.match_ratings = [self._cosmetics(p)["elo"] for p in (first, second)]
        self.session.new_game({
            "mode": "online",
            "player_name": first["name"],
            "opponent_name": second["name"],
            "chain_enabled": bool(first.get("chain_enabled", True)),
            "chain_auto": bool(first.get("chain_auto", False)),
        }, online_decks=(first["deck"], second["deck"]))
        self.session._chain_auto[1] = bool(second.get("chain_auto", False))
        self.session._chain_enabled[1] = bool(second.get("chain_enabled", True))  # noqa: SLF001
        self.phase, self.message = "playing", ("Rematch avviato." if rematch else "Partita online avviata.")
        self.rematch_votes.clear()
        self._update_listing("started")
        self._broadcast_state(start=True)

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            if self.role == "guest":
                if self.remote_snapshot is None:
                    raise ValueError("La partita online non e ancora iniziata.")
                return self.remote_snapshot
            if self.role == "host" and self.phase in {"playing", "rematch"}:
                with self.session.lock:
                    return self._snapshot_for_role(self.player_role)
        with self.session.lock:
            return self.session.snapshot()

    def _snapshot_for_role(self, role: str | None, *, ok: bool = True, message: str = "") -> dict[str, Any]:
        data = self.session.snapshot(ok=ok, message=message, viewer_idx=PLAYER_ROLES.get(role, 0),
                                     spectator=role not in PLAYER_ROLES)
        by_seat = {PLAYER_ROLES[p["role"]]: p for p in self.profiles.values() if p.get("role") in PLAYER_ROLES}
        game = data.get("game") or {}
        for relative, player in enumerate(game.get("players", [])):
            seat = player["index"]
            player.update(self._cosmetics(by_seat.get(seat, {})))
            player["elo"] = self.match_ratings[seat]
            if game.get("winner") is not None:
                dealt = self.session.engine.sin_inflicted
                player["rating"] = rating_change(
                    player["elo"], self.match_ratings[1-seat], relative == game["winner"],
                    game.get("surrendered") == seat, dealt[seat], dealt[1-seat],
                )
        return data

    def request(self, operation: str, payload: dict[str, Any]) -> dict[str, Any]:
        if operation not in {"action", "decision", "play_options", "activate_options"}:
            raise ValueError("Operazione multiplayer non consentita.")
        if self.phase != "playing":
            raise ValueError("La partita online non e attiva.")
        if self.player_role not in PLAYER_ROLES:
            raise ValueError("Gli spettatori non possono interagire con la partita.")
        if self.role == "host":
            result = self._execute(operation, payload, PLAYER_ROLES[self.player_role])
            if operation in {"action", "decision"}:
                self._after_game_operation()
            if isinstance(result.get("game"), dict):
                return self._snapshot_for_role(
                    self.player_role,
                    ok=bool(result.get("ok")),
                    message=str(result.get("message") or ""),
                )
            return result
        if not self.owner_id:
            raise ValueError("Host non disponibile.")
        return self._remote_call("request", {"operation": operation, "payload": payload}, self.owner_id)

    def _remote_call(self, kind: str, message: dict[str, Any], owner: str) -> dict[str, Any]:
        request_id, pending = uuid4().hex, _PendingReply(owner, kind == "profile_request")
        with self.lock:
            self._pending[request_id] = pending
        try:
            self._send_message({"kind": kind, "request_id": request_id, **message}, owner)
            if not pending.event.wait(6 if pending.profile else 45):
                if pending.profile:
                    raise BridgeError("Il profilo non ha risposto in tempo.")
                raise BridgeError("L'host non ha risposto. Controlla la connessione.")
            return pending.result or {"ok": False, "message": "Risposta multiplayer vuota."}
        finally:
            with self.lock:
                self._pending.pop(request_id, None)

    def _execute(self, operation: str, payload: dict[str, Any], actor_idx: int) -> dict[str, Any]:
        if operation == "action":
            return self.session.action(payload, network_actor_idx=actor_idx)
        if operation == "decision":
            pending = self.session.pending_decision or self.session._runtime_decision()  # noqa: SLF001
            if pending is None or int(pending["player_index"]) != actor_idx:
                return self.session.snapshot(ok=False, message="Nessuna scelta valida per questo giocatore.", viewer_idx=actor_idx)
            return self.session.resolve_decision(payload)
        if operation == "play_options":
            return self.session.play_options(payload, network_actor_idx=actor_idx)
        return self.session.activation_options(payload, network_actor_idx=actor_idx)

    def _after_game_operation(self, *, reply_to: str | None = None) -> None:
        winner = self.session.engine.state.winner if self.session.engine else None
        if winner is not None:
            with self.lock:
                self.finished_at = self.finished_at or int(time.time()*1000)
                self.phase, self.message = "rematch", "Partita terminata. Scegli se giocare il rematch."
                self.rematch_votes.clear()
        self._broadcast_state(exclude=reply_to)
        if winner is not None:
            self._broadcast_room()

    def _broadcast_state(self, *, start: bool = False, exclude: str | None = None) -> None:
        if self.role != "host" or self.phase not in {"playing", "rematch"}:
            return
        recipients = [(uid, str(p.get("role") or "spectator")) for uid, p in self.profiles.items()
                      if uid not in (self.user_id, exclude)]
        for user_id, role in recipients:
            with self.session.lock:
                snapshot = self._snapshot_for_role(role)
            self._send_message({"kind": "start" if start else "state", "snapshot": snapshot}, user_id)

    def _public_room(self) -> dict[str, Any]:
        return {"room_name": self.room_name, "phase": self.phase, "participants": [{
            **self._cosmetics(p),
            "id": uid, "name": p.get("name"), "role": p.get("role"), "ready": bool(p.get("ready")),
            "is_host": uid == self.owner_id, "rematch_vote": self.rematch_votes.get(uid),
        } for uid, p in self.profiles.items()]}

    def _broadcast_room(self) -> None:
        if self.role != "host":
            return
        room = self._public_room()
        for peer in list(self.profiles):
            if peer != self.user_id:
                try:
                    self._send_message({"kind": "room_state", "room": room}, peer)
                except BridgeError as exc:
                    self.message = f"Invio stato stanza non riuscito: {exc}"
        self._update_listing("started" if self.phase in {"playing", "rematch"} else self.phase)

    @staticmethod
    def _listing_ranks(players):
        return "|".join(f"{p.get('elo', 0)},{p.get('peak', 0)}" for p in players)

    def _update_listing(self, phase: str) -> None:
        if self.role != "host" or self.bridge is None or not self.lobby_id:
            return
        names = "|".join(str(p.get("name") or "") for p in self.profiles.values())
        listing = {
            "roomName": self.room_name, "passwordProtected": self.password_protected,
            "phase": phase, "playerNames": names, "playerRanks": self._listing_ranks(self.profiles.values()),
        }
        if listing != self._last_listing:
            try:
                self.bridge.request("update_lobby", listing, timeout=20)
                self._last_listing = listing
            except BridgeError:
                # The seat change already succeeded. Retry the public metadata on the next broadcast.
                self.message = "Aggiornamento lista stanze in attesa."


    def _send_message(self, message: dict[str, Any], peer_id: str) -> None:
        if self.bridge is None:
            raise BridgeError("Bridge EOS non avviato.")
        encoded = base64.b64encode(json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode()).decode("ascii")
        fragment_id = uuid4().hex
        chunks = [encoded[i:i + self._CHUNK_SIZE] for i in range(0, len(encoded), self._CHUNK_SIZE)] or [""]
        for index, chunk in enumerate(chunks):
            envelope = json.dumps({"v": 1, "room": self.lobby_id, "id": fragment_id, "i": index, "n": len(chunks), "d": chunk}, separators=(",", ":"))
            self.bridge.request("send_packet", {"remoteUserId": peer_id, "data": envelope}, timeout=20)

    def _event_loop(self, bridge: BridgeClient) -> None:
        while self.bridge is bridge:
            try:
                event = bridge.events.get(timeout=1)
            except queue.Empty:
                self._discard_old_fragments()
                continue
            try:
                with self.lock:
                    if self.bridge is bridge:
                        self._handle_bridge_event(event)
            except Exception as exc:
                with self.lock:
                    self.message = f"Errore multiplayer: {exc}"

    def _handle_bridge_event(self, event: dict[str, Any]) -> None:
        event_type, payload = str(event.get("type") or ""), dict(event.get("payload") or {})
        if event_type == "bridge_closed":
            self.bridge = None
            self.phase, self.message = "error", str(event.get("error") or "Connessione EOS interrotta.")
            return
        if event_type == "lobby_updated":
            members = [str(item) for item in payload.get("members", [])]
            if not self.active or payload.get("lobbyId", self.lobby_id) != self.lobby_id:
                return
            previous, self.members = set(self.members), members
            if self.role == "guest" and self.owner_id and self.owner_id not in members:
                self.phase, self.message = "return_browser", "L'host ha chiuso la stanza."
            elif self.role == "host":
                # Initiate the P2P connection once EOS confirms membership. An
                # earlier inbound connection may have arrived before this event.
                for uid in set(members) - previous - set(self.profiles):
                    if uid != self.user_id:
                        self._send_message({"kind": "welcome"}, uid)
                for user_id in previous - set(members):
                    self._remove_participant(user_id)
            return
        if event_type != "packet_received":
            return
        sender = str(payload.get("senderId") or "")
        if not self.active or not sender:
            return
        try:
            envelope = json.loads(str(payload.get("data") or ""))
            if not isinstance(envelope, dict) or envelope.get("room") != self.lobby_id:
                return
            fragment_id, index, total, chunk = str(envelope["id"]), int(envelope["i"]), int(envelope["n"]), str(envelope["d"])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            return
        if total < 1 or total > 512 or not 0 <= index < total:
            return
        key = (sender, fragment_id)
        with self.lock:
            assembly = self._fragments.setdefault(key, {"time": time.monotonic(), "total": total, "parts": {}})
            if assembly["total"] != total:
                self._fragments.pop(key, None)
                return
            assembly["parts"][index] = chunk
            if len(assembly["parts"]) != total:
                return
            encoded = "".join(assembly["parts"][part] for part in range(total))
            self._fragments.pop(key, None)
        try:
            message = json.loads(base64.b64decode(encoded, validate=True).decode())
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            return
        self._handle_message(sender, message)

    def _handle_message(self, sender: str, message: dict[str, Any]) -> None:
        kind = str(message.get("kind") or "")
        if kind in {"room_state", "join_rejected", "welcome", "start", "state"} and sender != self.owner_id:
            return
        if kind == "welcome" and self.role == "guest" and self._hello:
            self._hello_sent = time.monotonic()
            self._send_message(self._hello, sender)
            return
        if kind == "hello" and self.role == "host":
            profile = dict(message.get("profile") or {})
            if str(message.get("password") or "") != self._password:
                self._send_message({"kind": "join_rejected", "message": "Password della stanza errata."}, sender)
                return
            if sender in self.profiles:
                if self.phase in {"playing", "rematch"}:
                    with self.session.lock:
                        snapshot = self._snapshot_for_role(self.profiles[sender].get("role"))
                    self._send_message({"kind": "state", "snapshot": snapshot}, sender)
                self._send_message({"kind": "room_state", "room": self._public_room()}, sender)
                return
            participant_name = str(profile.get("name") or "Giocatore").replace("|", " ").strip()[:28] or "Giocatore"
            normalized_name = participant_name.casefold()
            if any(
                str(existing.get("name") or "").strip().casefold() == normalized_name
                for user_id, existing in self.profiles.items()
                if user_id != sender
            ):
                self._send_message({
                    "kind": "join_rejected",
                    "message": "Due partecipanti con lo stesso nome non possono partecipare alla stessa stanza.",
                }, sender)
                return
            auto_role = None
            if self.phase in {"deck_select", "playing", "rematch"} and self._players_assigned():
                if sum(1 for item in self.profiles.values() if item.get("role") == "spectator") >= 5:
                    self._send_message({"kind": "join_rejected", "message": "Posti spettatore esauriti."}, sender)
                    return
                auto_role = "spectator"
            if sender not in self.members:
                self.members.append(sender)
            self.profiles[sender] = {
                **self._cosmetics(profile),
                "name": participant_name,
                "role": auto_role,
                "deck": "",
                "ready": False,
                "chain_enabled": bool(profile.get("chain_enabled", True)),
                "chain_auto": bool(profile.get("chain_auto", False)),
            }
            if self.phase in {"playing", "rematch"}:
                with self.session.lock:
                    snapshot = self._snapshot_for_role("spectator")
                self._send_message({"kind": "start", "snapshot": snapshot}, sender)
            self.message = "Un giocatore e entrato nella stanza."
            self._broadcast_room()
            return
        if kind == "join_rejected" and self.role == "guest" and self.phase == "authenticating":
            self._hello = None
            self.phase, self.message = "rejected", str(message.get("message") or "Accesso rifiutato.")
            return
        if kind == "room_state" and self.role == "guest":
            room = dict(message.get("room") or {})
            if self.phase in {"rejected", "return_browser"}:
                return
            if not any(item.get("id") == self.user_id for item in room.get("participants", []) if isinstance(item, dict)):
                return
            self._hello = None
            self.room_name, self.phase = str(room.get("room_name") or self.room_name), str(room.get("phase") or "waiting")
            self.profiles = {str(item["id"]): dict(item) for item in room.get("participants", []) if isinstance(item, dict) and item.get("id")}
            self.player_role = self.profiles.get(self.user_id or "", {}).get("role")
            own_vote = self.profiles.get(self.user_id or "", {}).get("rematch_vote")
            if own_vote is not None and self.user_id:
                self.rematch_votes[self.user_id] = bool(own_vote)
            self.message = "Stanza aggiornata."
            return
        if kind in {"start", "state"} and self.role == "guest":
            snapshot = message.get("snapshot")
            if isinstance(snapshot, dict):
                self._hello = None
                self.remote_snapshot = snapshot
                if self.phase != "rematch":
                    self.phase = "playing"
                self.message = "Partita online avviata."
            return
        if kind in {"request", "room_request"} and self.role == "host" and sender in self.profiles:
            request_id = str(message.get("request_id") or "")
            try:
                if kind == "room_request":
                    self._apply_room_action(sender, str(message.get("action") or ""), dict(message.get("payload") or {}))
                    result = {"ok": True, "message": self.message}
                    self._broadcast_room()
                else:
                    operation = str(message.get("operation") or "")
                    if operation not in {"action", "decision", "play_options", "activate_options"}:
                        raise ValueError("Operazione multiplayer non consentita.")
                    role = self.profiles[sender].get("role")
                    if role not in PLAYER_ROLES:
                        raise ValueError("Gli spettatori non possono interagire.")
                    result = self._execute(operation, dict(message.get("payload") or {}), PLAYER_ROLES[role])
                    if isinstance(result.get("game"), dict):
                        result = self._snapshot_for_role(role, ok=bool(result.get("ok")), message=str(result.get("message") or ""))
                    # The reply already contains the requesting player's state.
                    if operation in {"action", "decision"}:
                        self._after_game_operation(reply_to=sender if "game" in result else None)
            except Exception as exc:
                result = {"ok": False, "message": str(exc)}
            self._send_message({"kind": "response", "request_id": request_id, "result": result}, sender)
            return
        if kind == "profile_request" and sender in self.profiles and self.player_role in PLAYER_ROLES:
            offset = message.get("offset")
            if self.phase in {"playing", "rematch"} and type(offset) is int and offset >= 0:
                self._send_message({"kind": "profile_response", "request_id": message.get("request_id"),
                                    "result": self._profile_page(offset)}, sender)
            return
        if kind == "profile_response" or (kind == "response" and self.role == "guest"):
            pending = self._pending.get(str(message.get("request_id") or ""))
            result = message.get("result")
            if (pending is not None and pending.peer == sender and isinstance(result, dict)
                    and pending.profile == (kind == "profile_response")):
                if kind == "profile_response":
                    result = {"ok": True, **self._cosmetics(result), **self._collection(result),
                              "more": bool(result.get("more") and result.get("history"))}
                pending.result = result
                if isinstance(result.get("game"), dict):
                    self.remote_snapshot = result
                pending.event.set()
            return
        if kind == "left":
            if self.role == "guest" and sender == self.owner_id:
                self.phase, self.message = "return_browser", "L'host ha chiuso la stanza."
            elif self.role == "host":
                self._remove_participant(sender)

    def _remove_participant(self, sender: str) -> None:
        profile = self.profiles.pop(sender, None)
        if not profile:
            return
        self.members = [uid for uid in self.members if uid != sender]
        self.message = "Un partecipante ha lasciato la stanza."
        if profile.get("role") in PLAYER_ROLES:
            self.phase = "waiting"
            self.rematch_votes.clear()
            for item in self.profiles.values():
                item["ready"], item["deck"] = False, ""
        self._broadcast_room()

    def _discard_old_fragments(self) -> None:
        cutoff = time.monotonic() - 30
        with self.lock:
            for key in [key for key, value in self._fragments.items() if float(value["time"]) < cutoff]:
                self._fragments.pop(key, None)

    def close(self) -> None:
        try:
            self.leave()
        finally:
            bridge = self.bridge
            self.bridge = None
            if bridge is not None:
                bridge.close()
