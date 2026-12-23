"""Exercise the actual opponent evaluator and web session, without mocking moves."""
import json
from pathlib import Path

import pytest

from holywar.core.state import CardInstance
from holywar.web import WebGameSession


DATA = Path(__file__).resolve().parents[1] / "holywar/data"
STARTERS = json.loads((DATA / "premade_decks.json").read_text(encoding="utf-8"))["decks"]


@pytest.mark.parametrize("permanent,zone", [
    ("Cenote Sacro", "artifacts"),
    ("Sif", "attack"),
    ("Muninn", "defense"),
    ("Fiume dei Morti", "building"),
])
def test_custode_evaluates_occupied_field_in_preparation(permanent, zone):
    session = WebGameSession(DATA / "cards.json", seed=11)
    state = session.engine.state
    player, cpu = state.players
    for uid, name, owner in [("placed", permanent, 0), ("building", "Valhalla", 1)]:
        card = next(c for c in session.cards if c.name == name)
        state.instances[uid] = CardInstance(uid, card, owner, card.faith)
    if zone == "building":
        player.building = "placed"
    else:
        getattr(player, zone)[0] = "placed"
    cpu.hand = ["building"]
    state.active_player = 1
    assert state.phase == "preparation"
    result = session.ai_step()
    assert result["ok"], result["message"]
    assert cpu.building == "building"


@pytest.mark.parametrize("deck", [d["id"] for d in STARTERS])
def test_custode_can_finish_opening_with_starter(deck):
    session = WebGameSession(DATA / "cards.json", seed=42, autoload=False)
    session.new_game({"mode": "ai", "opponent_deck": deck, "player_deck": STARTERS[0]["id"]})
    response = session.action({"type": "end_turn"})
    for _ in range(26):
        assert response["ok"], response["message"]
        if response["game"]["coin_toss"]["pending"]:
            return
        assert response["game"]["ai_pending"], response["game"].get("decision")
        response = session.ai_step()
    pytest.fail("Custode did not finish preparation")


def tactical_game():
    from holywar.core.engine import GameEngine, initial_match_flags
    from holywar.core.state import GameState, PlayerState
    from holywar.data.importer import load_cards_json

    cards = {card.name: card for card in load_cards_json(DATA / "cards.json")}
    players = [PlayerState.empty("CPU"), PlayerState.empty("Avversario")]
    engine = GameEngine(GameState(players, {}, 0, 3, "active", 2, flags=initial_match_flags()), seed=6)

    def put(side, zone, name="Seguace", strength=None, faith=None):
        from dataclasses import replace

        uid = "unit" + str(len(engine.state.instances))
        definition = replace(cards[name])
        if strength is not None:
            definition.strength = strength
        if faith is not None:
            definition.faith = faith
        engine.state.instances[uid] = CardInstance(uid, definition, side, definition.faith)
        row = getattr(players[side], zone)
        if None in row:
            row[row.index(None)] = uid
        else:
            row.append(uid)
        return uid

    for side in range(2):
        for _ in range(4):
            put(side, "deck", "Cura")
    return engine, put


def test_ai_takes_lethal_before_developing():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    put(0, "attack", strength=6)
    expensive = put(0, "hand", "Vishnu")
    engine.state.players[1].sin = 94
    choose_action(engine, 0, engine.rng)
    assert engine.state.winner == 0
    assert expensive in engine.state.players[0].hand


def test_ai_breaks_shield_with_weak_attacker_then_wins():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    strong = put(0, "attack", strength=10)
    weak = put(0, "attack", strength=1)
    engine.state.players[1].sin = 90
    engine.state.flags["attack_shield_turn"] = {"1": 3}
    choose_action(engine, 0, engine.rng)
    assert engine.state.instances[weak].exhausted
    assert not engine.state.instances[strong].exhausted
    choose_action(engine, 0, engine.rng)
    assert engine.state.winner == 0


def test_ai_uses_persephone_for_double_removal_without_touching_live_game_in_search():
    from copy import deepcopy
    from holywar.ai.simple_ai import _ranked_moves, choose_action

    engine, put = tactical_game()
    put(0, "attack", "Ade")
    put(0, "attack", "Persefone")
    targets = {put(1, "attack", faith=15), put(1, "artifacts", "Campana")}
    before = deepcopy(engine.state)
    initial_rng = engine.rng.getstate()
    ranked = _ranked_moves(engine, 0, engine.rng)
    assert ranked[0].kind == "activate"
    assert engine.state == before and not engine.table_events
    assert engine.rng.getstate() == initial_rng
    choose_action(engine, 0, engine.rng)
    assert targets.issubset(engine.state.players[1].graveyard)


def test_ai_holds_unusable_quick_card():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    heal = put(0, "hand", "Cura")
    assert choose_action(engine, 0, engine.rng, quick=[0]).message == "AI passa."
    assert engine.state.players[0].hand == [heal]


def test_ai_preserves_innate_before_other_cards_in_setup():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    engine.state.phase = "preparation"
    put(0, "hand", "Ame no Uzume")
    innate = put(0, "hand", "Danza degli spiriti")
    choose_action(engine, 0, engine.rng)
    assert innate in engine.state.flags["innate_active_uids"]["0"]
