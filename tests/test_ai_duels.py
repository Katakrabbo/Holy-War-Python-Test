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
