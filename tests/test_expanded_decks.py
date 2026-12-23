import json
from collections import Counter
from pathlib import Path

import pytest

from holywar.data import deck_builder
from holywar.data.importer import load_cards_json
from holywar.web import WebGameSession

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "holywar/data/cards.json"
PACK = json.loads((ROOT / "Holy War - 33 mazzi.json").read_text(encoding="utf-8"))


def test_import_expanded_pack(tmp_path, monkeypatch):
    monkeypatch.setattr(deck_builder, "PREMADE_STORE_PATH", tmp_path / "decks.json")
    monkeypatch.setattr(deck_builder, "_RUNTIME_PREMADE_DECKS", {})
    cards = load_cards_json(CARDS)
    report = deck_builder.import_runtime_deck_documents(cards, [PACK])
    assert not report["errors"], report["errors"]
    assert len(report["imported"]) == 33
    assert Counter(d["religion"] for d in report["imported"]) == dict.fromkeys(
        deck_builder.available_religions(cards), 3
    )
    kinds = {c.name: c.card_type for c in cards}
    for deck in PACK["decks"]:
        assert sum(c["qty"] for c in deck["cards"] if kinds[c["name"]] not in ("Innata", "Token")) == 45
    assert len(deck_builder.import_runtime_deck_documents(cards, [PACK])["skipped"]) == 33


@pytest.mark.parametrize("deck", PACK["decks"], ids=lambda d: d["name"])
def test_expanded_opening(deck, monkeypatch):
    session = WebGameSession(CARDS, seed=42, autoload=False)
    monkeypatch.setattr(deck_builder, "_RUNTIME_PREMADE_DECKS", {})
    deck_builder.register_premades_from_json(ROOT / "Holy War - 33 mazzi.json")
    session.new_game({"mode": "ai", "player_deck": PACK["decks"][0]["id"], "opponent_deck": deck["id"]})
    response = session.action({"type": "end_turn"})
    for _ in range(35):
        assert response["ok"], response["message"]
        if choice := response["game"].get("decision"):
            response = session.resolve_decision(
                {"id": choice["id"], "answer": choice["options"][0]["value"]}
            )
            continue
        if response["game"]["coin_toss"]["pending"]:
            return
        assert response["game"]["ai_pending"], response["game"].get("decision")
        response = session.ai_step()
    pytest.fail("Preparazione incompleta")
