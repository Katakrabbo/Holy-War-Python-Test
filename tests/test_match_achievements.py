from pathlib import Path

import pytest

from holywar.web import WebGameSession, runtime_cards
from holywar.effects.runtime import EffectSpec
from holywar.multiplayer.service import MultiplayerService


def duel(left, right):
    w = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    w.start_test_game(dict(mode="local", initial_draw=False, chain_enabled=False,
                           players=[dict(deck=["Cura"] * 5, **p) for p in (left, right)]))
    return w


@pytest.mark.parametrize("a,b,expected", [(5, 5, 10), (6, 4, 0), (6, 6, 12)])
def test_armageddon_real_ragnarok(a, b, expected):
    def board(size):
        return dict(attack=["Sif", "Muninn", "Huginn"], defense=["Neith"] * (size - 3))
    w = duel(dict(**board(a), hand=["Ragnarok"]), board(b))
    result = w.action(dict(type="play", uid=w.engine.state.players[0].hand[0]))
    assert result["ok"], result["message"]
    assert w.engine.records[0]["wipeSize"] == expected
    assert w.engine.records[1]["wipeSize"] == 0


def test_david_uses_effective_strength_and_actual_kill():
    w = duel(dict(attack=["Sif"]), dict(attack=["Muninn"]))
    e = w.engine
    p, q = e.state.players
    attacker, defender = p.attack[0], q.attack[0]
    e.state.instances[defender].definition.strength = e.get_effective_strength(attacker) + 24
    e.state.instances[defender].current_faith = 1
    assert e.attack(0, 0, 0).ok
    assert [r["battleKills"] for r in e.records] == [1, 0]
    assert e.records[0]["strengthGap"] == 24
    assert e.records[0]["attackDeclarations"] == 1
    assert not e.records[1]["strengthGap"]


def test_exiles_are_attributed_to_effect_and_stays_reset_on_revival():
    w = duel(dict(attack=["Sif"], graveyard=["Thor"]), dict(attack=["Muninn"]))
    e = w.engine
    p, q = e.state.players
    saint, victim, white = p.attack[0], q.attack[0], p.graveyard[0]
    for _ in range(3):
        e.achievements.end_turn(e.state)
    runtime_cards._apply_effect(e, 0, saint, [victim], EffectSpec(action="excommunicate_card_no_sin"))
    assert [r["enemyExiled"] for r in e.records] == [1, 0]
    assert [r["saintsExiled"] for r in e.records] == [1, 0]
    e.send_to_graveyard(0, saint)
    for uid in (saint, white):
        runtime_cards._apply_effect(e, 0, uid, [uid], EffectSpec(action="summon_target_to_field"))
    for _ in range(2):
        e.achievements.end_turn(e.state)
    row = e.records[0]
    assert row["longestStay"] == 3
    assert (row["revived"], row["summonedSaints"], row["whiteSummons"]) == (2, 2, 1)


def test_last_turn_and_counterattack_follow_seat():
    w = duel({}, {})
    e = w.engine
    e.gain_sin(0, 60, source=1)
    e.state.players[0].sin = 10
    e.state.turn_number += 1
    e.gain_sin(0, 15, source=1)
    e.gain_sin(0, 25, source=1)
    e.state.winner = 1
    a, b = w.snapshot(viewer_idx=1)["game"]["records"]
    assert a["received"] == 100 and not a["opponentTurn"]
    assert b["maxTurnSin"] == 60 and b["hit"] == 60
    assert b["lastTurnSin"] == 40 and b["opponentTurn"]


def test_profile_transfers_only_valid_earned_records():
    profile = dict(medals=[49, 59], badges=[49], medalRecords={"49": 40, "59": 73, "50": 900})
    assert MultiplayerService._collection(profile)["medalRecords"] == {"49": 40, "59": 73}
    assert MultiplayerService._cosmetics(profile)["badgeRecords"] == {"49": 40}


def test_thor_surviving_lethal_does_not_count_as_defeated():
    w = duel(dict(attack=["Sif"]), dict(attack=["Thor"], graveyard=["Tanngnjostr"]))
    e = w.engine
    p, q = e.state.players
    uid = q.attack[0]
    e.state.instances[uid].definition.strength = 40
    e.state.instances[uid].current_faith = 1
    e.choose_battle_survival_from_graveyard = lambda seat, source, choices: choices[0]
    assert e.attack(0, 0, 0).ok
    assert q.attack[0] == uid and e.records[0]["strengthGap"] == 0


def test_separate_effects_cannot_combine_to_earn_armageddon():
    board = dict(attack=["Sif", "Muninn", "Huginn"], defense=["Neith"] * 2)
    e = duel(board, board).engine
    p, q = e.state.players
    for player in (p, q):
        units = [u for u in player.attack + player.defense if u]
        runtime_cards._apply_effect(e, 0, p.deck[0], units, EffectSpec(action="send_to_graveyard"))
    assert not any(p.attack + p.defense + q.attack + q.defense)
    assert e.records[0]["wipeSize"] == 0


def test_final_report_times_freeze_and_decks_are_private(monkeypatch):
    now = 100
    monkeypatch.setattr("holywar.core.achievements.monotonic", lambda: now)
    w = duel({}, {})
    w._match_decks = ({"name": "A"}, {"name": "B"})
    assert w.snapshot()["game"]["own_deck"] is None
    now += 13
    w.action({"type": "end_turn"})
    now += 7
    w.engine.state.winner = 1
    game = w.snapshot(viewer_idx=1)["game"]
    assert game["duration_seconds"] == 20
    assert [row["turnsPlayed"] for row in game["records"]] == [1, 1]
    assert [row["turnSeconds"] for row in game["records"]] == [13, 7]
    assert game["own_deck"] == {"name": "B"}
    now += 50
    assert w.snapshot(viewer_idx=0)["game"]["duration_seconds"] == 20
    assert w.snapshot(spectator=True)["game"]["own_deck"] is None
