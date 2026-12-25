from pathlib import Path
import copy
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from holywar.core.state import CardInstance
from holywar.web import WebGameSession
from holywar.effects.runtime import EffectSpec, TargetSpec, runtime_cards
from holywar.scripting_api import RuleEventContext
from holywar.multiplayer.protocol import AuthoritativeMatch, MatchCommand, ProtocolError
from holywar.multiplayer.service import MultiplayerService
from holywar.data import deck_builder


def test_web_snapshot_hides_opponent_hand_and_exposes_real_cards() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    snapshot = session.snapshot()

    assert snapshot["ok"] is True
    assert snapshot["game"]["can_act"] is True
    assert snapshot["game"]["players"][0]["hand_count"] == 5
    assert snapshot["game"]["players"][0]["hand"][0]["name"]
    assert snapshot["game"]["players"][1]["hand"][0] == {
        "uid": snapshot["game"]["players"][1]["hand"][0]["uid"],
        "hidden": True,
    }


def test_catalogue_includes_tokens_and_maps_expansion_to_religion() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    cards = session.test_editor()["cards"]
    assert {card["name"] for card in cards} == {card.name for card in session.cards}
    assert any(card["card_type"] == "Token" for card in cards)
    assert next(card for card in cards if card["name"] == "Acqua")["religion"] == "Cristianesimo"


def test_sin_meter_religion_follows_player_and_resets_in_test_games() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    decks = {religion: key for key, religion, _ in deck_builder.available_premade_decks()}
    first, second = list(decks)[:2]
    session.new_game({"player_deck": decks[first], "opponent_deck": decks[second]})
    for viewer in (0, 1):
        for player in session.snapshot(viewer_idx=viewer)["game"]["players"]:
            assert player["religion"] == (first, second)[player["index"]]
    session.start_test_game({"players": [{"deck": ["Sif"]}, {"deck": ["Muninn"]}], "initial_draw": False})
    assert all(not player["religion"] for player in session.snapshot()["game"]["players"])


def test_web_config_identifies_the_packaged_application() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    assert session.config()["application"] == "holywar"


def test_application_session_can_start_without_preloading_a_match() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11, autoload=False)

    assert session.engine is None
    assert session.snapshot()["game"] is None


def test_online_snapshots_keep_each_players_hand_private() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})

    host = session.snapshot(viewer_idx=0)["game"]["players"]
    guest = session.snapshot(viewer_idx=1)["game"]["players"]

    assert host[0]["hand"][0].get("hidden") is not True
    assert host[1]["hand"][0]["hidden"] is True
    assert guest[0]["hand"][0].get("hidden") is not True
    assert guest[1]["hand"][0]["hidden"] is True


def test_online_spectator_sees_both_hands_but_cannot_act() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})

    snapshot = session.snapshot(viewer_idx=0, spectator=True)["game"]

    assert snapshot["spectator"] is True
    assert snapshot["can_act"] is False
    assert snapshot["players"][0]["hand"][0].get("hidden") is not True
    assert snapshot["players"][1]["hand"][0].get("hidden") is not True


def test_online_preparation_hides_opponent_field_until_both_confirm_coin_toss() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    opponent = session.engine.state.players[1]
    hidden_uid = opponent.hand.pop()
    opponent.attack[0] = hidden_uid

    preparing = session.snapshot(viewer_idx=0)["game"]
    assert preparing["players"][1]["field_hidden"] is True
    assert preparing["players"][1]["attack"] == [None, None, None]
    assert hidden_uid not in str(preparing)

    session.action({"type": "end_turn"}, network_actor_idx=0)
    tossed = session.action({"type": "end_turn"}, network_actor_idx=1)
    assert tossed["game"]["coin_toss"]["pending"] is True
    assert tossed["game"]["players"][1]["field_hidden"] is True

    waiting = session.action({"type": "confirm_coin_toss"}, network_actor_idx=0)
    assert waiting["game"]["coin_toss"]["pending"] is True
    assert waiting["game"]["players"][1]["field_hidden"] is True

    revealed = session.action({"type": "confirm_coin_toss"}, network_actor_idx=1)
    assert revealed["game"]["coin_toss"]["pending"] is False
    assert revealed["game"]["players"][0]["field_hidden"] is False


def test_online_action_rejects_player_without_priority() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    wrong_actor = 1 - session.engine.state.active_player

    response = session.action({"type": "end_turn"}, network_actor_idx=wrong_actor)

    assert response["ok"] is False
    assert "avversario" in response["message"].lower()


def test_online_player_can_surrender_during_opponents_turn() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    session.engine.state.active_player = 0

    response = session.action({"type": "surrender"}, network_actor_idx=1)

    assert response["ok"] is True
    assert response["game"]["winner"] == 0


def test_new_game_uses_the_saved_chain_default() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    response = session.new_game({"mode": "online", "chain_enabled": False})

    assert response["game"]["chain"]["enabled"] is False


def test_online_host_uses_assigned_player_two_during_preparation() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    session.engine.state.active_player = 1
    service = MultiplayerService(session)
    service.user_id = service.owner_id = "host"
    service.lobby_id = "lobby"
    service.role = "host"
    service.player_role = "player2"
    service.phase = "playing"
    service.members = ["host"]

    result = service.request("action", {"type": "end_turn"})

    assert result["ok"] is True
    assert result["game"]["viewer_index"] == 1


def test_online_host_tracks_hello_sender_before_broadcasting_room() -> None:
    service = MultiplayerService(WebGameSession(Path("holywar/data/cards.json"), seed=11))
    service.user_id = service.owner_id = "host"
    service.lobby_id = "lobby"
    service.role = "host"
    service.phase = "waiting"
    service.members = ["host"]
    service.profiles = {"host": {"name": "Host", "role": None, "deck": "", "ready": False}}

    with patch.object(service, "_broadcast_room") as broadcast:
        service._handle_message("guest", {"kind": "hello", "profile": {"name": "Guest"}, "password": ""})

    assert service.members == ["host", "guest"]
    assert service.profiles["guest"]["name"] == "Guest"
    broadcast.assert_called_once()


def test_online_room_rejects_duplicate_participant_names() -> None:
    service = MultiplayerService(WebGameSession(Path("holywar/data/cards.json"), seed=11))
    service.user_id = service.owner_id = "host"
    service.lobby_id = "lobby"
    service.role = "host"
    service.phase = "waiting"
    service.members = ["host"]
    service.profiles = {"host": {"name": "Pellegrino", "role": None, "deck": "", "ready": False}}

    with patch.object(service, "_send_message") as send, patch.object(service, "_broadcast_room") as broadcast:
        service._handle_message(
            "guest",
            {"kind": "hello", "profile": {"name": "  PELLEGRINO  "}, "password": ""},
        )

    assert "guest" not in service.members
    assert "guest" not in service.profiles
    send.assert_called_once_with({
        "kind": "join_rejected",
        "message": "Due partecipanti con lo stesso nome non possono partecipare alla stessa stanza.",
    }, "guest")
    broadcast.assert_not_called()


def test_online_room_requires_every_participant_to_choose_role() -> None:
    service = MultiplayerService(WebGameSession(Path("holywar/data/cards.json"), seed=11))
    service.user_id = service.owner_id = "host"
    service.lobby_id = "lobby"
    service.role = "host"
    service.phase = "waiting"
    service.profiles = {
        "host": {"name": "Host", "role": "player1", "deck": "", "ready": False},
        "guest": {"name": "Guest", "role": "player2", "deck": "", "ready": False},
        "third": {"name": "Third", "role": None, "deck": "", "ready": False},
    }

    with pytest.raises(ValueError, match="Ogni partecipante"):
        service._apply_room_action("host", "proceed", {})


def test_online_options_use_the_network_players_private_hand() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    guest_uid = session.engine.state.players[1].hand[0]

    options = session.play_options({"uid": guest_uid}, network_actor_idx=1)

    assert options["ok"] is True
    assert options["uid"] == guest_uid


def test_multiplayer_transport_reassembles_large_private_snapshots() -> None:
    class RecordingBridge:
        def __init__(self) -> None:
            self.packets: list[str] = []

        def request(self, operation: str, payload: dict, *, timeout: float = 45) -> dict:
            assert operation == "send_packet"
            self.packets.append(payload["data"])
            return {"sent": True}

    sender_session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    receiver_session = WebGameSession(Path("holywar/data/cards.json"), seed=12)
    sender = MultiplayerService(sender_session)
    receiver = MultiplayerService(receiver_session)
    bridge = RecordingBridge()
    sender.bridge = bridge  # type: ignore[assignment]
    receiver.role = "guest"
    sender.lobby_id = receiver.lobby_id = "lobby"
    receiver.owner_id = "host"
    receiver.members = ["host", "guest"]
    snapshot = sender_session.snapshot(viewer_idx=1)
    snapshot["game"]["logs"] = ["x" * 5000]

    sender._send_message({"kind": "state", "snapshot": snapshot}, "guest")
    for packet in bridge.packets:
        receiver._handle_bridge_event({
            "type": "packet_received",
            "payload": {"senderId": "host", "data": packet},
        })

    assert len(bridge.packets) > 1
    assert receiver.remote_snapshot == snapshot


def test_multiplayer_command_round_trip_and_validation() -> None:
    original = MatchCommand(
        match_id="match-1",
        sender_id="player-1",
        sequence=3,
        expected_revision=8,
        kind="end_turn",
    )

    restored = MatchCommand.from_dict(original.to_dict())

    assert restored == original
    invalid = original.to_dict()
    invalid["protocol_version"] = 999
    with pytest.raises(ProtocolError):
        MatchCommand.from_dict(invalid)


def test_authoritative_match_orders_commands_and_returns_private_snapshots() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"mode": "online"})
    assert session.engine is not None
    players = ("host", "guest")
    match = AuthoritativeMatch("match-1", session, players)
    active_id = players[session.engine.state.active_player]
    command = MatchCommand(
        match_id="match-1",
        sender_id=active_id,
        sequence=0,
        expected_revision=0,
        kind="end_turn",
    )

    result = match.apply(command)

    assert result["ok"] is True
    assert result["revision"] == 1
    assert result["ack_sequence"] == 0
    assert result["snapshots"]["host"]["game"]["players"][1]["hand"][0]["hidden"] is True
    assert result["snapshots"]["guest"]["game"]["players"][1]["hand"][0]["hidden"] is True
    with pytest.raises(ProtocolError, match="revisione"):
        match.apply(command)


def test_web_deck_editor_exposes_saved_decks_and_unique_catalogue() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    editor = session.deck_editor()

    assert editor["religions"]
    assert any(deck["id"] == "cristianesimo_b3_creatore" for deck in editor["decks"])
    names = [card["name"].casefold() for card in editor["cards"]]
    assert len(names) == len(set(names))
    assert all(card["card_type"].casefold() != "token" for card in editor["cards"])
    assert all(card["max_copies"] >= 1 for card in editor["cards"])


def test_web_deck_editor_uses_legacy_minimum_and_copy_limits() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    catalogue = session.deck_editor()["cards"]
    five_copy_card = next(card for card in catalogue if card["max_copies"] == 5)

    incomplete = session.validate_deck({"cards": [{"name": five_copy_card["name"], "qty": 6}]})

    assert incomplete["valid"] is False
    assert any("6/45" in error for error in incomplete["errors"])
    assert any("max 5" in error for error in incomplete["errors"])


def test_deck_editor_exports_and_imports_multiple_decks(tmp_path: Path) -> None:
    original_decks = copy.deepcopy(deck_builder._RUNTIME_PREMADE_DECKS)  # noqa: SLF001
    original_store = deck_builder.PREMADE_STORE_PATH
    try:
        deck_builder.PREMADE_STORE_PATH = tmp_path / "premade_decks.json"
        session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
        source_ids = [deck["id"] for deck in session.deck_editor()["decks"][:2]]

        exported = session.export_decks({"deck_ids": source_ids})

        assert exported["document"]["format"] == "holywar-decks"
        assert len(exported["document"]["decks"]) == 2

        first, second = copy.deepcopy(exported["document"]["decks"])
        first["id"] = "test_imported_first"
        second["id"] = "test_imported_second"
        imported = session.import_decks({
            "documents": [
                {"format": "holywar-decks", "version": 1, "decks": [first]},
                second,
            ]
        })

        assert imported["ok"] is True
        assert {deck["id"] for deck in imported["report"]["imported"]} == {
            "test_imported_first",
            "test_imported_second",
        }
        assert deck_builder.PREMADE_STORE_PATH.is_file()

        conflicting = copy.deepcopy(first)
        conflicting["name"] = f"{conflicting['name']} - copia"
        collision = session.import_decks({"documents": [conflicting]})
        collision_id = collision["report"]["imported"][0]["id"]
        assert collision_id != conflicting["id"]
        assert collision_id.startswith("test_imported_first_imported")

        assert deck_builder.delete_runtime_deck("cristianesimo_b3_creatore") is True
        config = session.config()
        assert config["defaults"]["player_deck"] in {deck["id"] for deck in config["decks"]}
        assert session.new_game({"mode": "ai"})["ok"] is True
    finally:
        deck_builder.PREMADE_STORE_PATH = original_store
        deck_builder._RUNTIME_PREMADE_DECKS.clear()  # noqa: SLF001
        deck_builder._RUNTIME_PREMADE_DECKS.update(original_decks)  # noqa: SLF001


def test_deck_import_skips_an_identical_existing_deck() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    deck_id = session.deck_editor()["decks"][0]["id"]
    exported = session.export_decks({"deck_ids": [deck_id]})

    result = session.import_decks({"documents": [exported["document"]]})

    assert result["report"]["imported"] == []
    assert result["report"]["skipped"]
    assert result["report"]["errors"] == []


def test_effect_target_options_include_complete_card_preview() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    uid = session.engine.state.players[0].hand[0]

    option = session._candidate_option(uid, 0)

    assert option["value"] == uid
    assert option["card"]["name"]
    assert "cost" in option["card"]
    assert "strength" in option["card"]
    assert "faith" in option["card"]
    assert "effect" in option["card"]


def test_card_preview_exposes_current_and_original_combat_values() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    uid = next(
        uid for uid, instance in session.engine.state.instances.items()
        if instance.definition.strength is not None and instance.definition.faith is not None
    )
    instance = session.engine.state.instances[uid]
    instance.current_faith = int(instance.definition.faith or 0) + 2

    card = session._card(uid)

    assert card is not None
    assert card["base_strength"] == instance.definition.strength
    assert card["base_faith"] == instance.definition.faith
    assert card["faith"] == int(instance.definition.faith or 0) + 2


def _move_named_card_to_hand(session: WebGameSession, player_idx: int, name: str) -> str:
    assert session.engine is not None
    player = session.engine.state.players[player_idx]
    uid = next(
        uid
        for uid, instance in session.engine.state.instances.items()
        if instance.owner == player_idx and instance.definition.name == name
    )
    for zone in (player.deck, player.white_deck, player.graveyard, player.excommunicated, player.hand):
        if uid in zone:
            zone.remove(uid)
    player.hand.append(uid)
    return uid


def _draw_control_test_payload(
    *,
    mode: str,
    active_player: int,
    player_attack: list[str] | None = None,
    player_artifacts: list[str] | None = None,
    opponent_attack: list[str] | None = None,
    opponent_artifacts: list[str] | None = None,
) -> dict:
    draw_cards = ["Preghiera", "Cura", "Meditazione", "Rinforzi", "Perdono"]
    return {
        "mode": mode,
        "active_player": active_player,
        "initial_draw": True,
        "players": [
            {
                "name": "Pellegrino",
                "deck": draw_cards,
                "attack": player_attack or [],
                "artifacts": player_artifacts or [],
            },
            {
                "name": "Custode",
                "deck": draw_cards,
                "attack": opponent_attack or [],
                "artifacts": opponent_artifacts or [],
            },
        ],
    }


def test_element_artifacts_activate_creator_only_with_complete_set() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game(
        _draw_control_test_payload(
            mode="local",
            active_player=0,
            player_artifacts=["Acqua", "Aria", "Fuoco", "Terra"],
        )
    )
    assert session.engine is not None

    cards = [session._card(uid) for uid in session.engine.state.players[0].artifacts]

    assert all(card is not None and card["can_activate"] is False for card in cards)

    complete_session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_artifacts=["Acqua", "Aria", "Fuoco", "Terra"],
    )
    payload["players"][0]["deck"].insert(0, "Dio, il Creatore")
    complete_session.start_test_game(payload)
    assert complete_session.engine is not None
    player = complete_session.engine.state.players[0]
    creator_uid = next(
        uid for uid in player.deck
        if complete_session.engine.state.instances[uid].definition.name == "Dio, il Creatore"
    )
    complete_cards = [complete_session._card(uid) for uid in player.artifacts]
    inspiration_before = player.inspiration + player.temporary_inspiration

    assert all(card is not None and card["can_activate"] is True for card in complete_cards)
    assert all(
        "evoca Dio, il Creatore dal tuo deck o mano senza pagare costo in Ispirazione" in card["effect"]
        for card in complete_cards if card is not None
    )

    waiting = complete_session.action({"type": "activate", "source": "r1", "target": creator_uid})

    decision = waiting["game"]["decision"]
    assert decision["title"] == "Scegli locazione evocazione"
    assert {option["value"] for option in decision["options"]} == {
        "a1", "a2", "a3", "d1", "d2", "d3"
    }

    result = complete_session.resolve_decision({"id": decision["id"], "answer": "a2"})

    assert result["ok"] is True
    assert creator_uid not in player.deck
    assert player.attack[1] == creator_uid
    assert player.inspiration + player.temporary_inspiration == inspiration_before


def test_campana_gains_turn_counter_and_spends_chosen_amount_to_buff_all_saints() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game(
        _draw_control_test_payload(
            mode="local",
            active_player=0,
            player_attack=["Araldo della Fine"],
            player_artifacts=["Campana"],
        )
    )
    assert session.engine is not None
    player = session.engine.state.players[0]
    campana_uid = next(uid for uid in player.artifacts if uid)
    campana = session.engine.state.instances[campana_uid]
    saint_uid = next(uid for uid in player.attack if uid)
    saint = session.engine.state.instances[saint_uid]

    assert "campana_counter:1" in campana.blessed
    campana.blessed.remove("campana_counter:1")
    campana.blessed.append("campana_counter:3")
    faith_before = int(saint.current_faith or 0)
    inspiration_before = player.inspiration + player.temporary_inspiration

    waiting = session.action({"type": "activate", "source": "r1"})
    decision = waiting["game"]["decision"]

    assert decision["title"] == "Campana"
    assert {option["value"] for option in decision["options"]} == {"1", "2", "3"}

    resolved = session.resolve_decision({"id": decision["id"], "answer": "2"})

    assert resolved["ok"] is True
    assert "campana_counter:1" in campana.blessed
    assert saint.current_faith == faith_before + 2
    assert player.inspiration + player.temporary_inspiration == inspiration_before


def test_calice_insanguinato_destroys_only_spiriti_vacui_at_end_turn() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_attack=["Araldo della Fine", "Spirito Vacuo"],
        player_artifacts=["Calice Insanguinato"],
    )
    payload["initial_draw"] = False
    payload["players"][0]["defense"] = [None, "Spirito Vacuo"]
    payload["players"][0]["sin"] = 5
    session.start_test_game(payload)
    assert session.engine is not None
    engine = session.engine
    owner = engine.state.players[0]
    opponent = engine.state.players[1]
    ordinary_uid = owner.attack[0]
    spirit_uids = {
        uid
        for uid in owner.attack + owner.defense
        if uid and engine.state.instances[uid].definition.name == "Spirito Vacuo"
    }

    session.action({"type": "end_turn"})

    assert ordinary_uid in owner.attack + owner.defense
    assert all(uid not in owner.attack + owner.defense for uid in spirit_uids)
    assert opponent.sin == 5 * len(spirit_uids)


def test_field_trigger_unbinds_when_caverna_profonda_returns_to_relicario() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_attack=["Pietra Focaia", "Pietra Levigata"],
        player_artifacts=["Caverna Profonda"],
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None
    engine = session.engine
    player = engine.state.players[0]
    caverna_uid = player.artifacts[0]
    first_stone, second_stone = player.attack[:2]
    assert caverna_uid and first_stone and second_stone

    engine.send_to_graveyard(0, first_stone)
    assert first_stone in player.deck
    assert first_stone not in player.graveyard

    assert runtime_cards._move_uid_to_zone(engine, caverna_uid, "relicario", 0)  # noqa: SLF001
    engine.send_to_graveyard(0, second_stone)

    assert caverna_uid in player.deck
    assert second_stone in player.graveyard
    assert second_stone not in player.deck


def test_source_bound_bonus_ends_when_its_permanent_leaves_the_field() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_attack=["Albero Sacro"],
        player_artifacts=["Corteccia"],
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None
    engine = session.engine
    target_uid = engine.state.players[0].attack[0]
    source_uid = engine.state.players[0].artifacts[0]
    assert target_uid and source_uid
    original_faith = engine.state.instances[target_uid].current_faith

    runtime_cards._apply_effect(  # noqa: SLF001
        engine,
        0,
        source_uid,
        [target_uid],
        EffectSpec(action="increase_faith", amount=5, duration="until_source_leaves"),
    )
    assert engine.state.instances[target_uid].current_faith == original_faith + 5

    assert runtime_cards._move_uid_to_zone(engine, source_uid, "relicario", 0)  # noqa: SLF001

    assert engine.state.instances[target_uid].current_faith == original_faith


def test_saint_target_filters_also_accept_tokens() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        opponent_attack=["Token Sacrificale"],
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None
    token_uid = session.engine.state.players[1].attack[0]
    assert token_uid is not None

    # The global Santo semantics include Tokens even when a legacy card script
    # lists only "santo" in its filter.
    saint_only = TargetSpec(type="cards_controlled_by_owner", owner="opponent", zone="field")
    saint_only.card_filter.card_type_in = ["santo"]
    assert token_uid in runtime_cards._collect_selectable_targets_for_manual_target(  # noqa: SLF001
        session.engine, 0, saint_only
    )


def test_sacrificio_naturale_tokens_advance_into_empty_front_slots() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(mode="local", active_player=0)
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None
    engine = session.engine
    source_uid = engine.state.players[0].deck[0]

    runtime_cards._apply_effect(  # noqa: SLF001
        engine,
        0,
        source_uid,
        [source_uid],
        EffectSpec(
            action="summon_generated_token",
            card_name="Token Sacrificale",
            amount=3,
            owner="opponent",
            zone="defense",
        ),
    )

    opponent = engine.state.players[1]
    assert all(uid is not None for uid in opponent.attack)
    assert opponent.defense == [None, None, None]
    assert all(engine.state.instances[uid].definition.name == "Token Sacrificale" for uid in opponent.attack if uid)


def test_anfibio_tossico_equips_to_a_token_damaged_in_battle() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_attack=["Anfibio Tossico"],
        opponent_attack=["Token Sacrificale"],
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None
    engine = session.engine
    anfibio_uid = engine.state.players[0].attack[0]
    token_uid = engine.state.players[1].attack[0]
    assert anfibio_uid and token_uid

    result = engine.attack(0, 0, 0)

    assert result.ok is True
    assert anfibio_uid not in engine.state.players[0].attack + engine.state.players[0].defense
    assert f"equipped_to:{token_uid}" in engine.state.instances[anfibio_uid].blessed
    assert f"equipped_by:{anfibio_uid}" in engine.state.instances[token_uid].blessed


def test_aquila_vorace_can_declare_a_normal_attack() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    payload = _draw_control_test_payload(
        mode="local",
        active_player=0,
        player_attack=["Aquila Vorace"],
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    assert session.engine is not None

    result = session.engine.attack(0, 0, None)

    assert result.ok is True
    assert session.engine.state.instances[session.engine.state.players[0].attack[0]].exhausted is True


def test_ptah_prompts_with_only_cards_drawn_this_turn_and_replaces_one() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    waiting = session.start_test_game(
        _draw_control_test_payload(mode="local", active_player=0, player_attack=["Ptah"])
    )

    assert session.engine is not None
    decision = waiting["game"]["decision"]
    drawn_before = list(session.engine.state.flags["cards_drawn_this_turn"]["0"])
    assert decision["title"] == "Ptah"
    assert decision["allow_cancel"] is True
    assert {option["value"] for option in decision["options"]} == set(drawn_before)
    assert len(drawn_before) == 3

    resolved = session.resolve_decision({"id": decision["id"], "answer": drawn_before[0]})

    assert resolved["game"]["decision"] is None
    assert len(session.engine.state.players[0].hand) == 3
    assert len(session.engine.state.flags["cards_drawn_this_turn"]["0"]) == 4


@pytest.mark.parametrize("chain_enabled", [True, False])
def test_faro_prompts_on_opponent_draw_without_revealing_card_and_replaces_it(chain_enabled: bool) -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.chain_enabled = chain_enabled

    waiting = session.start_test_game(
        _draw_control_test_payload(mode="local", active_player=1, player_artifacts=["Faro di Alessandria"])
    )

    assert session.engine is not None
    decision = waiting["game"]["decision"]
    assert decision["title"] == "Faro di Alessandria"
    assert {option["value"] for option in decision["options"]} == {"yes", "no"}
    assert all("card" not in option for option in decision["options"])
    assert decision["revealed_card"] is None

    resolved = session.resolve_decision({"id": decision["id"], "answer": "yes"})

    assert resolved["game"]["decision"] is None
    assert len(session.engine.state.players[1].hand) == 3
    assert len(session.engine.state.flags["cards_drawn_this_turn"]["1"]) == 4


def test_faro_can_decline_one_draw_and_trigger_again_on_the_next() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    waiting = session.start_test_game(
        _draw_control_test_payload(mode="local", active_player=1, player_artifacts=["Faro di Alessandria"])
    )
    assert session.engine is not None
    first = waiting["game"]["decision"]
    assert len(session.engine.state.players[1].hand) == 1

    waiting_again = session.resolve_decision({"id": first["id"], "answer": "no"})

    second = waiting_again["game"]["decision"]
    assert second["title"] == "Faro di Alessandria"
    assert len(session.engine.state.players[1].hand) == 2

    resolved = session.resolve_decision({"id": second["id"], "answer": "yes"})

    assert resolved["game"]["decision"] is None
    assert len(session.engine.state.players[1].hand) == 3
    assert len(session.engine.state.flags["cards_drawn_this_turn"]["1"]) == 4


@pytest.mark.parametrize(
    ("active_player", "opponent_attack", "opponent_artifacts"),
    [(1, ["Ptah"], []), (0, [], ["Faro di Alessandria"])],
)
def test_cpu_resolves_draw_control_choices(
    active_player: int,
    opponent_attack: list[str],
    opponent_artifacts: list[str],
) -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    result = session.start_test_game(
        _draw_control_test_payload(
            mode="ai",
            active_player=active_player,
            opponent_attack=opponent_attack,
            opponent_artifacts=opponent_artifacts,
        )
    )

    assert session.engine is not None
    drawn_player = active_player
    assert result["game"]["decision"] is None
    assert len(session.engine.state.players[drawn_player].hand) == 3
    assert len(session.engine.state.flags["cards_drawn_this_turn"][str(drawn_player)]) == 4


def test_opponent_draw_trigger_only_affects_the_correct_controller() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    session.start_test_game(
        _draw_control_test_payload(
            mode="local",
            active_player=0,
            player_attack=["Frate Curatore"],
            opponent_attack=["Frate Curatore"],
        )
    )

    assert session.engine is not None
    player_frate = session.engine.state.players[0].attack[0]
    opponent_frate = session.engine.state.players[1].attack[0]
    assert player_frate is not None and opponent_frate is not None
    assert session.engine.state.instances[player_frate].current_faith == 3
    assert session.engine.state.instances[opponent_frate].current_faith == 6


def test_no_target_effect_cards_are_ready_and_play_without_target() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    player = session.engine.state.players[0]
    player.sin = 8
    prayer_uid = _move_named_card_to_hand(session, 0, "Preghiera")

    prayer = session._card(prayer_uid, hand_owner=0)
    assert prayer is not None
    assert prayer["play_ready"] is True
    assert prayer["play_targeting"] == "none"
    assert prayer["play_requires_target"] is False

    result = session.action({"type": "play", "uid": prayer_uid})
    assert result["ok"] is True
    assert session.engine.state.players[0].sin == 3


def test_giudizio_universale_never_requests_a_manual_target() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    player = session.engine.state.players[0]
    judgment_uid = _move_named_card_to_hand(session, 0, "Giudizio Universale")
    buried_uid = player.deck.pop()
    player.graveyard.append(buried_uid)

    judgment = session._card(judgment_uid, hand_owner=0)
    assert judgment is not None
    assert judgment["play_ready"] is True
    assert judgment["play_requires_target"] is False

    result = session.action({"type": "play", "uid": judgment_uid})
    assert result["ok"] is True
    assert buried_uid not in player.graveyard
    assert judgment_uid in player.graveyard


def test_local_mode_rotates_the_revealed_player_after_end_turn() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    first = session.new_game({"mode": "local", "player_name": "Uno", "opponent_name": "Due"})
    assert first["game"]["mode"] == "local"
    assert first["game"]["players"][0]["name"] == "Uno"

    second = session.action({"type": "end_turn"})
    assert second["game"]["can_act"] is True
    assert second["game"]["viewer_index"] == 1
    assert second["game"]["players"][0]["name"] == "Due"
    assert second["game"]["players"][0]["hand"][0].get("hidden") is not True
    assert second["game"]["players"][1]["hand"][0].get("hidden") is True


def test_web_action_supports_direct_attack_when_enemy_has_no_saints() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    state = session.engine.state
    attacker_player = state.players[0]
    defender = state.players[1]
    state.phase = "main"
    attacker_uid = next(
        uid
        for uid in attacker_player.deck
        if session.engine.state.instances[uid].definition.card_type.lower() == "santo"
        and runtime_cards.get_can_attack(session.engine.state.instances[uid].definition.name)
    )
    attacker_player.deck.remove(attacker_uid)
    attacker_player.attack[0] = attacker_uid
    defender.attack = [None, None, None]
    defender.defense = [None, None, None]
    expected_damage = session.engine.get_effective_strength(attacker_uid)

    result = session.action({"type": "attack", "source": "a1", "target": None})

    assert result["ok"] is True
    assert "Attacco diretto riuscito" in result["message"]
    assert defender.sin == expected_damage
    assert session.engine.state.instances[attacker_uid].exhausted is True


def test_diboscamento_uses_reliquary_candidates_instead_of_board_targets() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"player_deck": "animismo_b3_cataclismi"})
    assert session.engine is not None
    player = session.engine.state.players[0]
    spell_uid = _move_named_card_to_hand(session, 0, "Diboscamento")

    card = session._card(spell_uid, hand_owner=0)
    options = session.play_options({"uid": spell_uid})

    assert card is not None
    assert card["play_requires_target"] is True
    assert len(options["steps"]) == 1
    step = options["steps"][0]
    assert step["zone"] == "deck"
    assert step["minimum"] == 1
    assert step["maximum"] == 3
    assert step["candidates"]
    assert all("Reliquiario" in item["label"] for item in step["candidates"])
    assert all(item["value"] in player.deck for item in step["candidates"])

    selected = [item["value"] for item in step["candidates"][:3]]
    result = session.action({"type": "play", "uid": spell_uid, "target": ",".join(selected)})
    assert result["ok"] is True
    assert all(uid in player.graveyard for uid in selected)


def test_ai_turn_is_exposed_one_move_at_a_time() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)

    waiting = session.action({"type": "end_turn"})
    assert waiting["game"]["ai_pending"] is True
    assert waiting["game"]["actual_active_player"] == 1

    with patch("holywar.web.choose_action", return_value=SimpleNamespace(ok=True, message="CPU gioca una carta.")) as choose:
        first_step = session.ai_step()
    choose.assert_called_once()
    assert first_step["message"] == "CPU gioca una carta."
    assert first_step["game"]["ai_pending"] is True

    completed = first_step
    pass_calls = 0
    while completed["game"]["ai_pending"] and pass_calls < 3:
        with patch("holywar.web.choose_action", return_value=SimpleNamespace(ok=True, message="AI passa.")) as choose:
            completed = session.ai_step()
        choose.assert_called_once()
        pass_calls += 1
    assert completed["game"]["ai_pending"] is False
    assert completed["game"]["coin_toss"]["pending"] is True

    started = session.action({"type": "confirm_coin_toss"})
    assert started["game"]["coin_toss"]["pending"] is False


def test_manual_activation_exposes_runtime_zone_candidates() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    player = session.engine.state.players[0]
    warrior_uid = next(
        uid
        for uid, instance in session.engine.state.instances.items()
        if instance.owner == 0 and instance.definition.name == "Guerriero Santificato"
    )
    for zone in (player.deck, player.hand):
        if warrior_uid in zone:
            zone.remove(warrior_uid)
    player.attack[0] = warrior_uid

    options = session.activation_options({"source": "a1"})

    assert len(options["steps"]) == 1
    assert options["steps"][0]["zone"] == "hand"
    assert options["steps"][0]["minimum"] == 1
    assert options["steps"][0]["maximum"] == 1
    assert {item["value"] for item in options["steps"][0]["candidates"]} == set(player.hand)


def test_monsone_keeps_its_two_independent_multiselects() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"player_deck": "animismo_b3_cataclismi"})
    assert session.engine is not None
    player = session.engine.state.players[0]
    spell_uid = _move_named_card_to_hand(session, 0, "Monsone")
    field_uid = next(uid for uid in player.deck if int(session.engine.state.instances[uid].definition.crosses or 99) <= 8)
    player.deck.remove(field_uid)
    player.attack[0] = field_uid

    options = session.play_options({"uid": spell_uid})

    assert options["formatter"] == "named_steps"
    assert options["target_prefix"] == "monsone"
    assert [step["key"] for step in options["steps"]] == ["discard", "return"]
    assert options["steps"][0]["maximum"] <= 3
    assert field_uid in {item["value"] for item in options["steps"][1]["candidates"]}


def test_sacrifice_play_exposes_exact_candidates_and_preserves_placement() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    player = session.engine.state.players[0]
    brigante_uid = _move_named_card_to_hand(session, 0, "Brigante")
    sacrifice_uid = next(
        uid for uid in player.deck
        if session.engine.state.instances[uid].definition.card_type.lower() == "santo"
    )
    player.deck.remove(sacrifice_uid)
    player.attack[0] = sacrifice_uid

    options = session.play_options({"uid": brigante_uid, "placement": "a2"})

    assert options["formatter"] == "sacrifice"
    assert options["placement"] == "a2"
    step = options["steps"][-1]
    assert step["key"] == "sacrifice"
    assert step["minimum"] == step["maximum"] == 1
    assert sacrifice_uid in {item["value"] for item in step["candidates"]}


def test_runtime_reveal_choice_is_exposed_and_resumed() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    player = session.engine.state.players[0]
    candidate = player.hand[0]
    reveal = player.hand[1]
    flags = session.engine.state.flags
    flags.update({
        "_runtime_waiting_for_reveal": True,
        "_runtime_reveal_card": reveal,
        "_runtime_choice_source": reveal,
        "_runtime_choice_owner": "0",
        "_runtime_choice_candidates": candidate,
        "_runtime_choice_min_targets": "1",
        "_runtime_choice_max_targets": "1",
        "_runtime_choice_title": "Scelta test",
    })
    decision = session.snapshot()["game"]["decision"]
    assert decision["source"] == "runtime"
    assert decision["options"][0]["value"] == candidate

    with patch.object(runtime_cards, "resume_pending_effect") as resume:
        result = session.resolve_decision({"id": decision["id"], "answer": candidate})
    resume.assert_called_once_with(session.engine)
    assert result["ok"] is True
    assert flags["_runtime_choice_selected"] == candidate


def test_chain_priority_is_paced_between_ai_and_player() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    session.engine.state.phase = "active"
    opponent = session.engine.state.players[1]
    quick_uid = next(
        uid for uid, instance in session.engine.state.instances.items()
        if instance.owner == 1 and instance.definition.card_type.lower() in {"benedizione", "maledizione"}
    )
    for zone in (opponent.deck, opponent.white_deck, opponent.graveyard, opponent.excommunicated, opponent.hand):
        if quick_uid in zone:
            zone.remove(quick_uid)
    opponent.hand.append(quick_uid)
    # The AI now checks that a response has a useful legal target before committing.
    for uid, name in (("chain-heal", "Cura"), ("chain-saint", "Seguace")):
        definition = next(c for c in session.cards if c.name == name)
        session.engine.state.instances[uid] = CardInstance(uid, definition, 1, definition.faith)
    opponent.attack[0] = "chain-saint"
    opponent.hand.append("chain-heal")
    player = session.engine.state.players[0]
    player_quick = next(
        uid for uid, instance in session.engine.state.instances.items()
        if instance.owner == 0 and instance.definition.card_type.lower() in {"benedizione", "maledizione"}
    )
    for zone in (player.deck, player.white_deck, player.graveyard, player.excommunicated, player.hand):
        if player_quick in zone:
            zone.remove(player_quick)
    player.hand.append(player_quick)
    session._start_chain(0)

    waiting = session.snapshot()
    assert waiting["game"]["chain"]["active"] is True
    assert waiting["game"]["chain"]["priority"] == 0
    assert waiting["game"]["ai_pending"] is False

    passed_first_priority = session.action({"type": "chain_pass"})
    assert passed_first_priority["game"]["ai_pending"] is True

    with patch.object(session.engine, "quick_play", return_value=SimpleNamespace(ok=True, message="Risposta rapida.")):
        answered = session.ai_step()
    assert answered["game"]["chain"]["priority"] == 0
    assert answered["game"]["can_act"] is True

    passed = session.action({"type": "chain_pass"})
    assert passed["game"]["ai_pending"] is True
    with patch.object(session.engine, "quick_play", return_value=SimpleNamespace(ok=False, message="Non valida.")):
        resolved = session.ai_step()
    assert resolved["game"]["chain"]["active"] is False


def test_chain_can_be_disabled_and_reenabled_from_topbar_setting() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    session.engine.state.phase = "active"
    opponent = session.engine.state.players[1]
    quick_uid = next(
        uid for uid, instance in session.engine.state.instances.items()
        if instance.owner == 1 and instance.definition.card_type.lower() in {"benedizione", "maledizione"}
    )
    for zone in (opponent.deck, opponent.white_deck, opponent.graveyard, opponent.excommunicated, opponent.hand):
        if quick_uid in zone:
            zone.remove(quick_uid)
    opponent.hand.append(quick_uid)

    disabled = session.action({"type": "set_chain", "enabled": False})
    assert disabled["game"]["chain"]["enabled"] is False
    session._start_chain(0)
    assert session.chain_active is True
    assert session.chain_priority_idx == 1

    session.chain_active = False
    session.chain_participants = []
    session.action({"type": "set_chain", "enabled": False}, network_actor_idx=1)
    session._start_chain(0)
    assert session.chain_active is False

    session.engine.state.active_player = 1
    session._start_chain(1)
    assert session.chain_active is False

    session.action({"type": "set_chain", "enabled": True}, network_actor_idx=1)
    session._start_chain(0)
    assert session.chain_active is True
    assert session.chain_priority_idx == 1


def test_new_entry_still_requests_consent_after_another_choice_with_chain_off():
    session = WebGameSession(Path("holywar/data/cards.json"))
    data = session.start_test_game({
        "mode": "ai", "initial_draw": False, "chain_enabled": False,
        "players": [
            {"hand": ["Paladino della Fede"], "defense": ["Sif"], "deck": ["Sif"]},
            {"deck": ["Sif"]},
        ],
    })
    uid = data["game"]["players"][0]["hand"][0]["uid"]
    session.engine.state.flags.update(_runtime_choice_ready=True, _runtime_choice_source="other")
    played = session.action({"type": "play", "uid": uid, "target": "a1"})
    assert played["game"]["decision"]["kind"] == "confirm"
    result = session.resolve_decision({"id": played["game"]["decision"]["id"], "answer": False})
    assert result["game"]["players"][0]["attack"][0]["uid"] == uid
    assert not result["game"]["chain"]["active"]


def test_chain_shift_only_opens_for_playable_responses_and_preserves_pending_priority():
    session = WebGameSession(Path("holywar/data/cards.json"))
    data = session.start_test_game({
        "mode": "ai", "initial_draw": False, "chain_enabled": False,
        "players": [
            {"hand": ["Guerriero Santificato", "Preghiera"], "deck": ["Sif"], "sin": 5},
            {"deck": ["Sif"]},
        ],
    })
    warrior, prayer = data["game"]["players"][0]["hand"]
    shift = {"type": "chain_shift", "match_id": session.match_id}
    session._start_chain(0)
    assert not session.chain_active
    assert session.action(dict(shift, held=True))["ok"]
    played = session.action({"type": "play", "uid": warrior["uid"], "target": "a1"})
    assert played["game"]["chain"]["quick_cards"] == [prayer["uid"]]
    assert session.action(dict(shift, held=False))["ok"]
    assert session.chain_active and not session.chain_enabled
    session.action({"type": "chain_pass"})
    session._start_chain(0)
    assert not session.chain_active
    session.action(dict(shift, held=True))
    session.engine.state.players[0].hand.clear()
    session._start_chain(1)
    assert not session.chain_active


def test_chain_never_opens_during_preparation() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    assert session.engine.state.phase == "preparation"
    for player_idx in (0, 1):
        player = session.engine.state.players[player_idx]
        quick_uid = next(
            uid for uid, instance in session.engine.state.instances.items()
            if instance.owner == player_idx
            and instance.definition.card_type.lower() in {"benedizione", "maledizione"}
        )
        for zone in (player.deck, player.white_deck, player.graveyard, player.excommunicated, player.hand):
            if quick_uid in zone:
                zone.remove(quick_uid)
        player.hand.append(quick_uid)

    session._start_chain(0)
    assert session.chain_active is False


def test_preparation_resolves_own_automatic_effects_but_isolates_opponent_side() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    assert session.engine is not None
    engine = session.engine
    engine.state.active_player = 0
    assert engine.state.phase == "preparation"

    own_source = next(uid for uid, inst in engine.state.instances.items() if inst.owner == 0)
    own_target = next(uid for uid, inst in engine.state.instances.items() if inst.owner == 0 and uid != own_source)
    enemy_target = next(uid for uid, inst in engine.state.instances.items() if inst.owner == 1)
    own_before = engine.state.instances[own_target].current_faith or 0
    enemy_before = engine.state.instances[enemy_target].current_faith or 0

    # Mandatory effects on the preparing player's own side still resolve.
    runtime_cards._apply_effect(  # noqa: SLF001
        engine,
        0,
        own_source,
        [own_target],
        EffectSpec(action="increase_faith", amount=2),
    )
    assert engine.state.instances[own_target].current_faith == own_before + 2

    # The same automatic resolution cannot touch a hidden opposing card or
    # apply an opponent-scoped player effect during preparation.
    runtime_cards._apply_effect(  # noqa: SLF001
        engine,
        0,
        own_source,
        [enemy_target],
        EffectSpec(action="increase_faith", amount=2),
    )
    runtime_cards._apply_effect(  # noqa: SLF001
        engine,
        0,
        own_source,
        [],
        EffectSpec(action="inflict_sin", amount=3, target_player="opponent"),
    )
    assert engine.state.instances[enemy_target].current_faith == enemy_before
    assert engine.state.players[1].sin == 0

    candidates = runtime_cards._collect_selectable_targets_for_manual_target(  # noqa: SLF001
        engine,
        0,
        TargetSpec(type="cards_controlled_by_owner", owner="both", zone="field"),
    )
    assert all(engine.state.instances[uid].owner == 0 for uid in candidates)
    assert runtime_cards._collect_selectable_targets_for_manual_target(  # noqa: SLF001
        engine,
        0,
        TargetSpec(type="cards_controlled_by_owner", owner="opponent", zone="field"),
    ) == []
    assert runtime_cards._eval_condition_node(  # noqa: SLF001
        RuleEventContext(engine=engine, player_idx=0, event="on_enter", payload={}),
        0,
        {"my_saints_lt_opponent": True},
    ) is False


def test_opponent_permanents_do_not_trigger_during_hidden_preparation() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"opponent_deck": "phdk_b1_volere"})
    assert session.engine is not None
    engine = session.engine
    engine.state.active_player = 0
    opponent_source = next(
        uid for uid, inst in engine.state.instances.items()
        if inst.owner == 1 and inst.definition.name == "Volere di Ph"
    )
    drawn_uid = engine.state.players[0].hand[0]
    runtime_cards.on_enter_bind_triggers(engine, 1, opponent_source)

    engine._emit_event("on_card_drawn", 0, card=drawn_uid, player=0)

    assert engine.state.players[0].sin == 0


@pytest.mark.parametrize("phase", ["preparation", "active"])
def test_cataclisma_ciclico_forces_owner_target_choice_even_with_chain_disabled(phase) -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"player_deck": "animismo_b3_cataclismi"})
    assert session.engine is not None
    engine = session.engine
    owner = engine.state.players[0]
    opponent = engine.state.players[1]
    cataclisma_uid = next(
        uid for uid, instance in engine.state.instances.items()
        if instance.owner == 0 and instance.definition.name == "Cataclisma Ciclico"
    )
    own_saint = next(uid for uid in owner.deck if engine.state.instances[uid].definition.card_type.lower() == "santo")
    opponent_saint = next(uid for uid in opponent.deck if engine.state.instances[uid].definition.card_type.lower() == "santo")
    for uid, player in ((cataclisma_uid, owner), (own_saint, owner), (opponent_saint, opponent)):
        for zone in (player.deck, player.white_deck, player.hand, player.graveyard, player.excommunicated):
            if uid in zone:
                zone.remove(uid)
    owner.artifacts[0] = cataclisma_uid
    owner.attack[0] = own_saint
    opponent.attack[0] = opponent_saint
    owner.sin = 5
    engine.state.phase = phase
    runtime_cards.on_enter_bind_triggers(engine, 0, cataclisma_uid)
    session.action({"type": "set_chain", "enabled": False})

    waiting = session._run_and_snapshot(lambda: engine._emit_event("on_my_turn_start", 0, player=0))

    decision = waiting["game"]["decision"]
    assert waiting["game"]["chain"]["enabled"] is False
    assert decision["title"] == "Cataclisma Ciclico"
    if phase == "preparation":
        assert [option["value"] for option in decision["options"]] == [own_saint]
        resolved = session.resolve_decision({"id": decision["id"], "answer": own_saint})
        assert resolved["ok"] and own_saint in owner.graveyard
        assert opponent.attack[0] == opponent_saint and opponent.sin == 0
        return
    assert {option["value"] for option in decision["options"]} == {own_saint, opponent_saint}
    assert opponent.attack[0] == opponent_saint  # no auto-target before the answer

    resolved = session.resolve_decision({"id": decision["id"], "answer": opponent_saint})

    assert resolved["ok"] is True
    assert opponent_saint in opponent.graveyard
    assert owner.sin == 4


def test_cataclisma_ciclico_destroys_itself_when_no_saints_exist() -> None:
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.new_game({"player_deck": "animismo_b3_cataclismi"})
    assert session.engine is not None
    engine = session.engine
    owner = engine.state.players[0]
    cataclisma_uid = next(
        uid for uid, instance in engine.state.instances.items()
        if instance.owner == 0 and instance.definition.name == "Cataclisma Ciclico"
    )
    if cataclisma_uid in owner.deck:
        owner.deck.remove(cataclisma_uid)
    owner.artifacts[0] = cataclisma_uid
    for player in engine.state.players:
        player.attack = [None, None, None]
        player.defense = [None, None, None]
    runtime_cards.on_enter_bind_triggers(engine, 0, cataclisma_uid)

    engine._emit_event("on_my_turn_start", 0, player=0)

    assert owner.artifacts[0] is None
    assert cataclisma_uid in owner.graveyard


def test_empty_library_survives_updated_bundle_until_explicit_restore(tmp_path, monkeypatch):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    initial = session.deck_editor()["decks"]
    for deck in initial:
        session.delete_deck({"id": deck["id"]})
    updated = tmp_path / "next-release.json"
    initial[0]["name"] = "Nuova edizione"
    updated.write_text(json.dumps({"decks": initial}), encoding="utf-8")
    monkeypatch.setattr(deck_builder, "_DEFAULT_PREMADE_SOURCE_PATH", updated)
    deck_builder.reset_runtime_premades()
    assert session.config()["decks"] == []
    with pytest.raises(ValueError, match="Deck Editor"):
        session.new_game({})
    assert session.restore_decks()["count"] == len(initial)
    deck_builder.reset_runtime_premades()
    assert session.restore_decks()["count"] == 0
    assert deck_builder.get_runtime_premade(initial[0]["id"])["name"] == "Nuova edizione"
    assert session.new_game({})["ok"]


def test_restore_preserves_edited_and_custom_decks_and_stale_preference():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    edited, deleted = session.deck_editor()["decks"][:2]
    edited["name"] = "Edizione personale"
    session.save_deck(edited)
    custom = session.save_deck({**edited, "id": None, "name": "Copia personale"})["deck"]
    session.delete_deck(deleted)
    assert session.new_game({"player_deck": deleted["id"]})["ok"]
    assert session.restore_decks()["count"] == 1
    deck_builder.reset_runtime_premades()
    assert deck_builder.get_runtime_premade(edited["id"])["name"] == edited["name"]
    assert deck_builder.get_runtime_premade(custom["id"])["name"] == "Copia personale"


def test_auto_skips_empty_target_pool_then_rechecks_priority():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    state = session.engine.state
    state.phase = "active"
    p, other = state.players
    other.hand.clear()
    p.attack = [None] * 3
    p.defense = [None] * 3
    cards = {card.name: card for card in session.cards}
    for uid, name in (("quick", "Cura Rapida"), ("one", "Sif"), ("two", "Muninn")):
        state.instances[uid] = CardInstance(uid, cards[name], 0, cards[name].faith)
    p.hand = ["quick"]
    session.action({"type": "set_chain", "enabled": True, "auto": True})
    session._start_chain(0)
    assert not session.chain_active
    p.attack[:2] = ["one", "two"]
    session._start_chain(0)
    assert session.chain_active
    p.hand.clear()
    session._after_quick_response(0)
    assert not session.chain_active


def test_hand_cost_and_placement_follow_actual_board():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    state = session.engine.state
    p = state.players[0]
    card = next(card for card in session.cards if card.name == "Sif")
    for uid in ("field", "held"):
        state.instances[uid] = CardInstance(uid, card, 0, card.faith)
    p.hand = ["held"]
    p.attack[0] = "field"
    p.inspiration = p.temporary_inspiration = 0
    preview = session._card("held", hand_owner=0)
    assert not preview["play_ready"]
    assert "a1" not in preview["placements"]
    state.flags["drawn_play_cost_override_until_turn_end"] = {"0": {"held": 0}}
    preview = session._card("held", hand_owner=0)
    assert preview["cost"] == 0 and preview["play_ready"]
    assert session.engine.play_card(0, 0, preview["placements"][0]).ok


def test_tutorial_can_be_completed_without_saved_decks():
    for deck_id, _, _ in deck_builder.available_premade_decks():
        deck_builder.delete_runtime_deck(deck_id)
    deck_builder.reset_runtime_premades()
    session = WebGameSession(Path("holywar/data/cards.json"))
    assert session.snapshot()["game"] is None
    data = session.start_test_game({
        "mode": "ai", "active_player": 0, "initial_draw": False,
        "players": [
            {"hand": ["Guerriero Santificato", "Preghiera"], "deck": ["Sif"], "sin": 5},
            {"deck": ["Sif"], "sin": 97},
        ],
    })
    warrior, prayer = data["game"]["players"][0]["hand"]
    played = session.action({"type": "play", "uid": warrior["uid"], "target": "a1"})
    assert played["game"]["chain"]["quick_cards"] == [prayer["uid"]]
    response = session.action({"type": "play", "uid": prayer["uid"]})
    assert response["game"]["players"][0]["sin"] == 0
    assert not response["game"]["chain"]["active"]
    result = session.action({"type": "attack", "source": "a1"})
    assert result["game"]["winner"] == 0
    assert result["game"]["players"][1]["sin"] == 100


@pytest.mark.parametrize("name", ["Meditazione", "Assalto", "Monsone"])
def test_discard_picker_hides_only_the_played_copy(name):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game({
        "mode": "ai", "initial_draw": False,
        "players": [
            {"hand": [name, name, "Sif"], "deck": ["Muninn"]},
            {"artifacts": ["Acqua"], "deck": ["Sif"]},
        ],
    })
    source, other, saint = session.engine.state.players[0].hand
    steps = session.play_options({"uid": source})["steps"]
    assert [entry["value"] for entry in steps[0]["candidates"]] == [other, saint]
    if name == "Assalto":
        assert [entry["card"]["name"] for entry in steps[1]["candidates"]] == ["Acqua"]


def test_meditazione_alone_has_no_discard_candidate():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    game = session.start_test_game({
        "mode": "ai", "initial_draw": False,
        "players": [{"hand": ["Meditazione"], "deck": ["Sif"]}, {"deck": ["Muninn"]}],
    })["game"]
    card = game["players"][0]["hand"][0]
    assert not card["play_ready"]
    assert session.play_options({"uid": card["uid"]})["steps"][0]["candidates"] == []


def test_bulk_deletion_persists_only_selected_decks():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    initial = [deck["id"] for deck in session.config()["decks"]]
    result = session.delete_deck({"deck_ids": initial[:2]})
    assert {d["id"] for d in result["editor"]["decks"]} == set(initial[2:])
    deck_builder.reset_runtime_premades()
    assert session.config() == result["config"]
    assert session.restore_decks()["count"] == 2


def test_bulk_deletion_rejects_stale_selection_and_rolls_back_write_failure():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    initial = session.config()
    ids = [deck["id"] for deck in initial["decks"][:2]]
    with pytest.raises(ValueError):
        session.delete_deck({"deck_ids": [*ids, "not-a-deck"]})
    assert session.config() == initial
    with patch.object(deck_builder, "export_premades_json", side_effect=OSError("disk full")):
        with pytest.raises(OSError):
            session.delete_deck({"deck_ids": ids})
    assert session.config() == initial
    deck_builder.reset_runtime_premades()
    assert session.config() == initial


def test_albero_sacro_pescata_e_passaggio_alla_cpu():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11, autoload=False)
    payload = _draw_control_test_payload(mode="ai", active_player=0)
    payload["players"][0]["deck"] = ["Albero Sacro", "Cura", "Cura"]
    response = session.start_test_game(payload)
    for name, slot, phase in [("Albero Sacro", "a1", "draw"), ("Token Albero", "a2", "end")]:
        decision = response["game"]["decision"]
        assert decision["prompt"] == "Evoca " + name
        assert session.engine.state.flags["runtime_state"]["phase"] == phase
        response = session.resolve_decision({"id": decision["id"], "answer": slot})
        assert response["ok"]
    state = session.engine.state
    assert state.active_player == 1 and state.flags["runtime_state"]["phase"] == "main"
    assert not response["game"].get("decision")
    assert [state.instances[u].definition.name for u in state.players[0].attack if u] == [
        "Albero Sacro", "Token Albero"
    ]


def test_micelio_confirm_displays_source_effect_only_to_chooser():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11, autoload=False)
    payload = _draw_control_test_payload(
        mode="local", active_player=0, player_attack=["Micelio del sottobosco", "Albero di Pietra"]
    )
    payload["initial_draw"] = False
    session.start_test_game(payload)
    engine = session.engine
    source, tree = engine.state.players[0].attack[:2]
    response = session._run_and_snapshot(lambda: engine.destroy_saint_by_uid(0, tree))
    decision = response["game"]["decision"]
    try:
        assert decision["kind"] == "confirm"
        assert decision["source_card"]["name"] == "Micelio del sottobosco"
        assert decision["source_card"]["effect"] == engine.state.instances[source].definition.effect_text
        assert session.snapshot(viewer_idx=1)["game"].get("decision") is None
        assert session.snapshot(spectator=True)["game"].get("decision") is None
    finally:
        session.resolve_decision({"id": decision["id"], "answer": False})


def test_card_counters_follow_individual_permanents():
    from holywar.effects.card_scripts.operations import Effect

    session = WebGameSession(Path("holywar/data/cards.json"), seed=11, autoload=False)
    payload = _draw_control_test_payload(
        mode="local", active_player=0, player_attack=["Ame no Uzume"], player_artifacts=["Campana"]
    )
    payload["players"][0]["building"] = ["Altare dei Sette Sigilli"]
    payload["initial_draw"] = False
    session.start_test_game(payload)
    engine = session.engine
    player = engine.state.players[0]
    saint, bell = player.attack[0], player.artifacts[0]
    ctx = Effect(engine, 0, saint)
    ctx.add(saint, "Danza", 2)
    assert session._card(bell)["counters"] == {"Segnalini": 1}
    for _ in range(2):
        runtime_cards._apply_effect(
            engine, 0, bell, [bell], EffectSpec(action="add_source_counter", flag="campana_counter")
        )
    runtime_cards.set_player_counter(engine, 0, "sigilli", 5)
    assert session._card(saint)["counters"] == {"Danza": 2}
    assert session._card(bell)["counters"] == {"Segnalini": 3}
    assert session._card(player.building)["counters"] == {"Sigilli": 5}
    assert "counters" not in session._card(saint, hidden=True)
    ctx.spend("Danza", 2, [saint])
    runtime_cards.set_player_counter(engine, 0, "sigilli", 0)
    assert session._card(saint)["counters"] == session._card(player.building)["counters"] == {}


@pytest.mark.parametrize("second_index", [1, 2])
def test_morena_selects_two_stones_in_one_decision(second_index):
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11, autoload=False)
    payload = _draw_control_test_payload(mode="local", active_player=0)
    payload["initial_draw"] = False
    payload["players"][0].update(
        hand=["Spirito della morena"],
        graveyard=["Pietra Bianca", "Albero di Pietra", "Pietra Bianca", "Pietra Bianca", "Cura"],
    )
    session.start_test_game(payload)
    player = session.engine.state.players[0]
    grave = player.graveyard.copy()
    response = session.action({"type": "play", "uid": player.hand[0], "target": "a1"})
    decision = response["game"]["decision"]
    assert decision["kind"] == "multi"
    assert decision["minimum"] == decision["maximum"] == 2
    assert {o["value"] for o in decision["options"]} == set(grave[:4])
    for invalid in ([grave[0]], [grave[0], grave[0]], [grave[0], grave[4]], grave[:3]):
        rejected = session.resolve_decision({"id": decision["id"], "answer": invalid})
        assert not rejected["ok"] and player.graveyard == grave
    chosen = [grave[0], grave[second_index]]
    done = session.resolve_decision({"id": decision["id"], "answer": chosen})
    assert done["ok"] and not done["game"].get("decision")
    assert set(chosen) <= set(player.deck)
    assert player.graveyard == [uid for uid in grave if uid not in chosen]


@pytest.mark.parametrize("name", ["Veggenza", "Inventario", "Esploratrice"])
def test_choice_order_is_the_actual_draw_order(name):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game({
        "mode": "ai", "initial_draw": False,
        "players": [
            {"hand": [name], "deck": ["Cura", "Sif", "Thor", "Cura", "Loki", "Muninn"]},
            {"deck": ["Sif"]},
        ],
    })
    player = session.engine.state.players[0]
    before = list(reversed(player.deck))
    result = session.action({"type": "play", "uid": player.hand[0], "target": "a1" if name == "Esploratrice" else ""})
    decision = result["game"]["decision"]
    if name == "Esploratrice":
        result = session.resolve_decision({"id": decision["id"], "answer": before[1]})
        assert before[1] in player.hand
        before.remove(before[1])
        decision = result["game"]["decision"]
    assert decision["preserve_order"]
    values = [o["value"] for o in decision["options"]]
    n = 3 if name == "Esploratrice" else 5
    assert values == before[:n]
    invalid = session.resolve_decision({"id": decision["id"], "answer": [values[0]] * n})
    assert not invalid["ok"]
    order = values[1:] + values[:1]
    result = session.resolve_decision({"id": decision["id"], "answer": order})
    assert result["ok"] and not result["game"]["decision"]
    expected = before[n:] + order if name == "Inventario" else order + before[n:]
    assert list(reversed(player.deck)) == expected
    session.engine.draw_cards(0, 1)
    assert player.hand[-1] == expected[0]


def test_anubi_selects_one_saint_then_only_requests_placement():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game({
        "mode": "ai", "initial_draw": False,
        "players": [
            {"attack": ["Anubi"], "graveyard": ["Sif", "Loki"], "deck": ["Cura"]},
            {"graveyard": ["Thor"], "deck": ["Sif"]},
        ],
    })
    player = session.engine.state.players[0]
    source = player.attack[0]
    target = player.graveyard[1]
    steps = session.activation_options({"source": "a1"})["steps"]
    assert len(steps) == 1
    assert {o["value"] for o in steps[0]["candidates"]} == set(player.graveyard)
    result = session.action({"type": "activate", "source": "a1", "target": target})
    decision = result["game"]["decision"]
    assert decision["kind"] == "summon_slot"
    result = session.resolve_decision({"id": decision["id"], "answer": "a2"})
    assert result["ok"] and not result["game"]["decision"]
    assert source in player.graveyard and player.attack[1] == target


def test_nefti_resumes_after_voragine_and_summons_in_chosen_slot():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game(dict(mode="local", initial_draw=False, players=[
        dict(hand=["Voragine"], deck=["Cura"]),
        dict(attack=["Nefti"], graveyard=["Set"], deck=["Sif"])]))
    session.chain_enabled = False
    actor, other = session.engine.state.players
    chosen = other.graveyard[0]
    result = session.action(dict(type="play", uid=actor.hand[0], target=other.attack[0]))
    assert result["message"] == "Scelta richiesta."
    for answer in (chosen, "a2"):
        decision = result["game"]["decision"]
        assert decision["player_index"] == 1
        result = session.resolve_decision(dict(id=decision["id"], answer=answer))
    assert other.attack[1] == chosen and chosen not in other.graveyard
    assert "Set in Attacco 2" in result["message"]
    assert result["game"]["decision"] is None


def test_two_fari_get_independent_answers_before_next_draw():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.chain_enabled = False
    session.start_test_game(_draw_control_test_payload(
        mode="local", active_player=1, player_artifacts=["Faro di Alessandria"] * 2))
    assert not session.chain_enabled
    first = session.snapshot()["game"]["decision"]
    assert first["source_card"]["effect"]
    second = session.resolve_decision(dict(id=first["id"], answer="no"))["game"]["decision"]
    assert first["card_uid"] != second["card_uid"]
    assert len(session.engine.state.players[1].hand) == 1
    result = session.resolve_decision(dict(id=second["id"], answer="yes"))
    assert result["ok"]
    assert len(session.engine.state.flags["cards_drawn_this_turn"]["1"]) >= 2


@pytest.mark.parametrize("accept", [False, True])
def test_seth_choice_with_chain_disabled(accept):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game(dict(mode="local", initial_draw=False, players=[
        dict(hand=["Seth"], deck=["Osiride", "Cura"]), dict(deck=["Sif"])]))
    session.chain_enabled = False
    player = session.engine.state.players[0]
    target = player.deck[0]
    decision = session.action(dict(type="play", uid=player.hand[0], target="a1"))["game"]["decision"]
    assert decision["kind"] == "confirm" and "Osiride" in decision["source_card"]["effect"]
    session.resolve_decision(dict(id=decision["id"], answer=accept))
    assert (target in player.graveyard) == accept


@pytest.mark.parametrize("card, count", [("Cura", 1), ("Cura Rapida", 2), ("Cura Totale", 3)])
def test_healing_message_matches_selected_saints(card, count):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    names = ["Sif", "Muninn", "Han Xiangzi"]
    session.start_test_game(dict(mode="local", initial_draw=False, players=[
        dict(hand=[card], attack=names, deck=["Cura"]), dict(deck=["Sif"])]))
    player = session.engine.state.players[0]
    result = session.action(dict(type="play", uid=player.hand[0], target=",".join(player.attack[:count])))
    assert result["ok"]
    assert [name in result["message"] for name in names] == [i < count for i in range(3)]
    assert result["message"].count("Fede") == count


@pytest.mark.parametrize("accept", [False, True])
def test_thor_can_decline_or_choose_the_second_rescue_card(accept):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game(dict(mode="local", chain_enabled=False, initial_draw=False, players=[
        dict(attack=["Ra"], deck=["Cura"]),
        dict(attack=["Thor"], graveyard=["Tanngnjostr", "Tanngrisnir"], deck=["Sif"])]))
    player = session.engine.state.players[1]
    thor, sacrifice = player.attack[0], player.graveyard[1]
    decision = session.action(dict(type="attack", source="a1", target="a1"))["game"]["decision"]
    assert decision["card_uid"] == thor and decision["player_index"] == 1
    result = session.resolve_decision(dict(id=decision["id"], answer=accept))
    if accept:
        decision = result["game"]["decision"]
        result = session.resolve_decision(dict(id=decision["id"], answer=sacrifice))
        assert player.excommunicated == [sacrifice]
        assert player.attack[0] == thor and session.engine.state.instances[thor].current_faith == 4
    else:
        assert thor in player.graveyard and not player.excommunicated
    assert result["game"]["decision"] is None


def test_profanatore_confirms_before_choosing_an_artifact():
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game(dict(mode="local", chain_enabled=False, initial_draw=False, players=[
        dict(hand=["Profanatore"], graveyard=["Cura", "Radici", "Gungnir"], deck=["Cura"]),
        dict(deck=["Sif"])]))
    player = session.engine.state.players[0]
    options = player.graveyard[1:]
    decision = session.action(dict(type="play", uid=player.hand[0], target="a1"))["game"]["decision"]
    assert decision["kind"] == "confirm"
    decision = session.resolve_decision(dict(id=decision["id"], answer=True))["game"]["decision"]
    assert decision["minimum"] == decision["maximum"] == 1
    assert [o["value"] for o in decision["options"]] == options
    result = session.resolve_decision(dict(id=decision["id"], answer=options[1]))
    assert player.hand == [options[1]]
    assert result["game"]["decision"] is None
