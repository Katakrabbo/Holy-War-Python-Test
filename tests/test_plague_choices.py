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


@pytest.mark.parametrize("faith, expected", [(2, 2), (3, 3), (4, 1)])
def test_enemy_lethal_faith_loss_is_blocked_without_refunding_spell(faith, expected):
    session = setup("Tempesta")
    session.start_test_game({"initial_draw": False, "players": [
        {"hand": ["Tempesta"], "deck": ["Sif"]},
        {"attack": ["Sif", BEARER], "defense": ["Sentinella del Labirinto"], "deck": ["Sif"]},
    ]})
    engine = session.engine
    player, enemy = engine.state.players
    spell = player.hand[0]
    protected, other = enemy.attack[:2]
    engine.state.instances[protected].current_faith = faith
    engine.state.instances[other].current_faith = 6
    result = session.action({"type": "play", "uid": spell})
    assert result["ok"], result["message"]
    assert spell in player.graveyard
    assert enemy.attack[0] == protected
    assert engine.state.instances[protected].current_faith == expected
    assert engine.damage_taken.get(protected, 0) == faith - expected
    assert engine.state.instances[other].current_faith == 3


def test_bearer_excluded_from_allied_and_enemy_choices():
    session = setup()
    session.start_test_game({"initial_draw": False, "players": [
        {"hand": ["Piaga: Morte del Bestiame"], "attack": [BEARER], "deck": ["Sif"]},
        {"attack": [BEARER, "Sif"], "deck": ["Sif"]},
    ]})
    player, enemy = session.engine.state.players
    uid = player.hand[0]
    options = session.play_options({"uid": uid})["steps"][0]["candidates"]
    assert {item["value"] for item in options} == {enemy.attack[1]}
    for protected in (player.attack[0], enemy.attack[0]):
        assert not session.engine.play_card(0, 0, protected).ok
        assert uid in player.hand


def test_plagues_cannot_be_used_in_enemy_turn():
    from holywar.effects.runtime import runtime_cards

    session = setup(FROGS)
    engine = session.engine
    player = engine.state.players[0]
    engine.state.active_player = 1
    assert not runtime_cards.can_activate(engine, 0, player.attack[0])[0]
    uid = player.hand[0]
    assert not engine.quick_play(0, 0).ok
    assert player.hand == [uid]
    engine.state.active_player = 0
    assert engine.quick_play(0, 0).ok


def test_each_plague_spell_rejected_before_targeting_in_enemy_turn():
    import json
    from holywar.effects.runtime import runtime_cards

    cards = json.loads(Path("holywar/data/cards.json").read_text(encoding="utf-8"))
    spells = [card["name"] for card in cards if card["name"].startswith("Piaga")
              and card["card_type"].lower() in {"maledizione", "benedizione"}]
    assert len(spells) >= 10
    for name in spells:
        engine = setup(name).engine
        engine.state.active_player = 1
        uid = engine.state.players[0].hand[0]
        valid, reason = runtime_cards.can_play(engine, 0, uid)
        assert not valid and "condizioni attuali" in reason, name


def test_immunity_on_saint_itself_prevents_lethal_area_damage():
    session = setup()
    session.start_test_game({"initial_draw": False, "players": [
        {"hand": ["Tempesta"], "deck": ["Sif"]},
        {"attack": ["Ykkn\u00f8dar"], "deck": ["Sif"]},
    ]})
    engine = session.engine
    player, enemy = engine.state.players
    uid = enemy.attack[0]
    engine.state.instances[uid].current_faith = 1
    assert engine.play_card(0, 0).ok
    assert enemy.attack[0] == uid and engine.state.instances[uid].current_faith == 1
    assert not player.hand
