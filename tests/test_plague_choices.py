from pathlib import Path

import pytest

from holywar.web import WebGameSession


HAIL = "Piaga: Grandine di Fuoco"
FROGS = "Piaga: Rane Invasive"
WATER = "Piaga: Acque di Sangue"
BEARER = "Portatore delle Piaghe"


def setup(spell=HAIL, artifact=True, searchable=True):
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game({
        "initial_draw": False,
        "players": [
            {"deck": ["Sif", HAIL if spell == WATER else WATER, HAIL if spell == FROGS else FROGS] if searchable else ["Sif"], "hand": [spell],
             "attack": [BEARER], "graveyard": ["Piaga Ignota"]},
            {"deck": ["Sif"], "attack": ["Albero di Pietra"], "artifacts": ["Terra"] if artifact else []},
        ],
    })
    return session


def answer(session, result, value):
    decision = result["game"]["decision"]
    assert decision and (value is None or value in {item["value"] for item in decision["options"]})
    response = session.resolve_decision({"id": decision["id"], "answer": value})
    assert response["ok"], response["message"]
    return response


def copy(session):
    result = session.action({"type": "activate", "source": "a1"})
    assert result["ok"]
    spell = session.engine.state.players[0].hand[0]
    return answer(session, result, spell)


@pytest.mark.parametrize("copied", [False, True])
@pytest.mark.parametrize("artifact", ["absent", "skip", "destroy"])
@pytest.mark.parametrize("search", ["absent", "skip", "take"])
def test_hail_independent_choices(copied, artifact, search):
    session = setup(artifact=artifact != "absent", searchable=search != "absent")
    engine = session.engine
    player, enemy = engine.state.players
    spell = player.hand[0]
    relic = enemy.artifacts[0]
    chosen = player.deck[-1] if search == "take" else None
    destroy = relic if artifact == "destroy" else None
    before = len(player.deck)
    if copied:
        result = copy(session)
        if relic:
            first = result["game"]["decision"]["id"]
            result = answer(session, result, destroy)
        if search != "absent":
            decision = result["game"]["decision"]
            assert decision and (not relic or decision["id"] != first)
            assert {item["card"]["name"] for item in decision["options"]} == {WATER, FROGS}
            result = answer(session, result, chosen)
    else:
        steps = session.play_options({"uid": spell})["steps"]
        assert [step["action_index"] for step in steps] == [1, 2]
        result = session.action({"type": "play", "uid": spell,
                                 "target": f"seq:1={destroy or ''};;2={chosen or ''}"})
    assert result["ok"] and not result["game"]["decision"]
    assert engine.state.instances[enemy.attack[0]].current_faith == 5
    assert (enemy.artifacts[0] is not None) == (artifact == "skip")
    assert len(player.deck) == before - bool(chosen)
    assert player.hand == ([spell] if copied else []) + ([chosen] if chosen else [])
    if copied:
        assert not engine.can_activate_once_per_turn(player.attack[0])
    assert player.sin == 2
    assert (spell in player.graveyard) == (not copied)
    assert not engine.state.flags.get("_runtime_copied_play_card")


@pytest.mark.parametrize("spell,zone,penalty,damage", [
    (WATER, "deck", 1, 0),
    ("Piaga: Mosche d'Egitto", "deck", 2, 0),
    ("Piaga: Tenebre d'Egitto", "deck", 1, 0),
    (FROGS, "graveyard", 1, 6),
    ("Piaga: Zanzare del Deserto", "graveyard", 1, 0),
    ("Piaga: Morte dei Primogeniti", "graveyard", 1, 4),
    ("Piaga: Ulcere della Carne", "graveyard", 1, 3),
    ("Piaga: Morte del Bestiame", "graveyard", 2, 11),
])
@pytest.mark.parametrize("copied", [True, False])
def test_other_plagues(spell, zone, penalty, damage, copied):
    session = setup(spell)
    player, enemy = session.engine.state.players
    template = player.hand[0]
    chosen = getattr(player, zone)[-1]
    if copied:
        result = copy(session)
    else:
        steps = session.play_options({"uid": template})["steps"]
        values = []
        for step in steps:
            options = {o["value"] for o in step["candidates"]}
            target = next(uid for uid in [chosen, enemy.attack[0], enemy.artifacts[0]] if uid in options)
            values.append(f"{step['action_index']}={target}")
        result = session.action({"type": "play", "uid": template, "target": "seq:" + ";;".join(values) if steps else None})
        assert result["ok"], result["message"]
    for _ in range(4):
        decision = result["game"]["decision"]
        if not decision:
            break
        options = [item["value"] for item in decision["options"]]
        result = answer(session, result, next(uid for uid in [chosen, enemy.attack[0], enemy.artifacts[0]] if uid in options))
    assert not result["game"]["decision"]
    assert player.hand == ([template] if copied else []) + [chosen]
    assert player.sin == penalty
    assert enemy.sin == damage


def test_unknown_plague_fills_only_empty_spaces_when_copied():
    session = setup("Piaga Ignota")
    player, enemy = session.engine.state.players
    original = enemy.attack[0]
    result = copy(session)
    assert not result["game"]["decision"]
    assert enemy.attack[0] == original
    assert all(session.engine.state.instances[uid].definition.name == "Token Piaga"
               for uid in enemy.attack[1:] + enemy.defense)
    assert player.sin == 0
