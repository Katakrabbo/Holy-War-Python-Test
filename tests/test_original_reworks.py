from pathlib import Path

import pytest

from holywar.web import WebGameSession


def play(name, **zones):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    player = dict(hand=[name] + zones.pop("extra", []), deck=["Cura"], sin=20, **zones)
    session.start_test_game(dict(mode="local", initial_draw=False, chain_enabled=False,
                                 players=[player, dict(attack=["Sif"], deck=["Cura"])]))
    state = session.engine.state
    p = state.players[0]
    result = session.action(dict(type="play", uid=p.hand[0], target="a1"))
    for _ in range(4):
        decision = result["game"]["decision"]
        if not decision:
            break
        result = session.resolve_decision(dict(id=decision["id"], answer=decision["options"][0]["value"]))
    assert result["game"]["decision"] is None
    return state, p, result["ok"]


@pytest.mark.parametrize("zone", ["extra", "graveyard"])
def test_iside_summons_osiride_once(zone):
    state, p, ok = play("Iside", **{zone: ["Osiride"]})
    assert ok and p.inspiration == 3 and p.sin == 16
    assert [state.instances[u].definition.name for u in p.attack if u] == ["Iside", "Osiride"]
    assert not p.hand and not p.graveyard


@pytest.mark.parametrize("card, cost", [("Fenrir", 8), ("Jormungandr", 10), ("Osiride", 10)])
def test_direct_summon(card, cost):
    state, p, ok = play(card)
    assert ok and p.inspiration == 10 - cost
    enemy = state.instances[state.players[1].attack[0]]
    assert enemy.current_faith == (2 if card == "Jormungandr" else 4)
    assert p.sin == (16 if card == "Osiride" else 20)


@pytest.mark.parametrize("third, legal", [("Chiesa", True), ("Cura", False)])
def test_volcano_counts_only_structures(third, legal):
    state, p, ok = play("Vulcano", graveyard=["Gungnir", "Radici", third])
    assert ok == legal
    assert p.inspiration == (1 if legal else 10)
    assert len(p.graveyard) == 3


@pytest.mark.parametrize("count", [5, 6])
def test_manifestation_threshold(count):
    state, p, ok = play("Manifestazione di Ph-Dak'Gaph", excommunicated=(["Loki", "Muninn", "Sif"] * 2)[:count])
    assert ok == (count == 6)
    assert p.inspiration == 10
    assert len([u for u in p.attack if u]) == (2 if ok else 0)
