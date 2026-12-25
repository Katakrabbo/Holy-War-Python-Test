from collections import Counter
from pathlib import Path

import pytest

from holywar.ai import elite
from holywar.data import deck_builder
from holywar.web import WebGameSession


def session():
    return WebGameSession(Path("holywar/data/cards.json"), seed=17, autoload=False)


def test_elite_pool_is_private_and_complete(monkeypatch):
    s = session()
    library = s.deck_editor()["decks"]
    available = s.config()["decks"]
    first = available[0]["id"]
    assert len(set(elite._DECKS)) == 33
    assert Counter(religion for religion, _ in elite._DECKS) == dict.fromkeys(
        deck_builder.available_religions(s.cards), 3)
    for entry in elite._DECKS:
        religion, cards = entry
        assert s.validate_deck({"cards": [dict(name=n, qty=q) for n, q in cards]})["valid"]
        if "Ra" in dict(cards):
            assert "Nun" in dict(cards)
        monkeypatch.setattr(elite.random, "choice", lambda pool: entry)
        game = s.new_game(dict(mode="ai", player_deck=first, ai_deck_mode="elite",
                               opponent_deck=first))["game"]
        enemy = game["players"][1]
        assert enemy["religion"] == religion
        assert all(not card.get("name") for card in enemy["hand"])
        assert "deck" not in enemy
        assert Counter(i.definition.name for i in s.engine.state.instances.values()
                       if i.owner == 1) == dict(cards)
        assert s.engine.records[1]["startingDeckSize"] == 45
    assert library == s.deck_editor()["decks"]
    assert available == s.config()["decks"]
    with pytest.raises(ValueError):
        deck_builder.export_runtime_decks(["elite_05_1"])


def test_random_and_manual_only_use_library(monkeypatch):
    s = session()
    decks = deck_builder.available_premade_decks()
    monkeypatch.setattr(elite.random, "choice", lambda pool: pool[-1])
    for mode, deck in [("random", decks[-1]), ("manual", decks[0])]:
        s.new_game(dict(mode="ai", ai_deck_mode=mode, opponent_deck=decks[0][0]))
        expected = deck_builder.get_runtime_premade(deck[0])
        assert Counter(i.definition.name for i in s.engine.state.instances.values()
                       if i.owner == 1) == dict(expected["cards"])
    with pytest.raises(ValueError):
        s.new_game(dict(mode="ai", ai_deck_mode="manual", opponent_deck="elite_01_1"))
    for mode in ("online", "local"):
        with pytest.raises(ValueError):
            s.new_game(dict(mode=mode, ai_deck_mode="elite"))


def test_imported_copy_is_playable_and_independent():
    s = session()
    religion, entries = elite._DECKS[0]
    deck = dict(id="elite_01_1", name="Elite importato", religion=religion,
                cards=[dict(name=n, qty=q) for n, q in entries])
    report = deck_builder.import_runtime_deck_documents(s.cards, [{"decks": [deck]}])
    assert len(report["imported"]) == 1
    s.new_game(dict(mode="ai", player_deck=deck["id"], ai_deck_mode="elite"))
    assert Counter(i.definition.name for i in s.engine.state.instances.values()
                   if i.owner == 0) == dict(entries)
    deck_builder.delete_runtime_deck(deck["id"])
    assert len(elite._DECKS) == 33
