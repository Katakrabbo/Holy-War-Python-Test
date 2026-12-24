from pathlib import Path

import pytest

from holywar.web import WebGameSession
from holywar.multiplayer.service import MultiplayerService
from holywar.effects.runtime import EffectSpec, runtime_cards


def duel(hand):
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game({
        "initial_draw": False,
        "players": [
            {"deck": ["Muninn"], "hand": hand, "attack": ["Sif"]},
            {"deck": ["Sif"], "attack": ["Sif", "Muninn"], "defense": ["Sif"], "artifacts": ["Terra"]},
        ],
    })
    return session


def test_uragano_locations_and_public_action():
    session = duel(["Uragano"])
    engine = session.engine
    player, enemy = engine.state.players
    steps = session.play_options({"uid": player.hand[0]})["steps"]
    assert {c["zone"] for c in steps[0]["candidates"]} == {"Attacco 1", "Attacco 2", "Difesa 1"}
    assert all(c["side"] == "Avversario" for step in steps for c in step["candidates"])
    assert steps[1]["candidates"][0]["zone"] == "Artefatto 1"
    target = f"seq:0={enemy.defense[0]};;1={enemy.artifacts[0]}"
    assert engine.play_card(0, 0, target).ok
    view = session.snapshot(viewer_idx=1)["game"]
    assert view["events"][-1]["name"] == "Uragano"
    assert view["events"][-1]["actor"] == 0
    assert view["totals"] is None
    assert not any("[DESTROY_TRACE]" in line for line in view["logs"])
    assert enemy.defense[0] is None and enemy.artifacts[0] is None
    assert engine.sin_inflicted[0] == 4


def test_multiple_equipment_and_cleanup():
    session = duel(["Bende Consacrate", "Bende Consacrate"])
    engine = session.engine
    player = engine.state.players[0]
    items = list(player.hand)
    for _ in items:
        assert engine.play_card(0, 0, player.attack[0]).ok
    card = session.snapshot(viewer_idx=1)["game"]["players"][1]["attack"][0]
    assert [item["uid"] for item in card["equipment"]] == items
    assert all(item["effect"] for item in card["equipment"])
    engine.destroy_any_card(0, items[0])
    card = session.snapshot()["game"]["players"][0]["attack"][0]
    assert [item["uid"] for item in card["equipment"]] == items[1:]
    assert any("Equipaggiamento rimosso" in line for line in engine.state.logs)


def test_statistics_ignore_self_damage_healing_and_viewer_changes():
    session = duel(["Preghiera"])
    engine = session.engine
    engine.gain_sin(0, 15, source=0)
    engine.gain_sin(1, 8, source=0)
    engine.reduce_sin(1, 5)
    assert engine.play_card(0, 0).ok
    engine.state.winner = 0
    for viewer in (0, 1):
        totals = session.snapshot(viewer_idx=viewer)["game"]["totals"]
        assert totals == [{"plays": {"Preghiera": 1}, "sin": 8}, {"plays": {}, "sin": 0}]
    assert session.snapshot(spectator=True)["game"]["totals"] is None


def test_hidden_preparation_events_do_not_reveal_cards():
    session = duel(["Preghiera"])
    engine = session.engine
    engine.state.phase = "preparation"
    engine.record_table_action("play", 0, engine.state.players[0].hand[0])
    assert session.snapshot(viewer_idx=1)["game"]["events"] == []
    assert session.snapshot(viewer_idx=0)["game"]["events"][0]["name"] == "Preghiera"


@pytest.mark.parametrize("method", ["direct", "battle", "effect"])
def test_winning_sin_is_credited_in_full(method):
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game({
        "initial_draw": False,
        "players": [
            {"deck": ["Sif"], "attack": ["Pietra Levigata"]},
            {"deck": ["Sif"], "attack": [] if method == "direct" else ["Pietra Levigata"]},
        ],
    })
    engine = session.engine
    engine.gain_sin(1, 95, source=0)
    if method == "effect":
        source, target = (p.attack[0] for p in engine.state.players)
        runtime_cards._apply_effect(engine, 0, source, [target], EffectSpec(action="decrease_faith", amount=6))
        engine.check_win_conditions()
    else:
        expected = engine.state.players[1].attack[0]
        response = session.action({"type": "attack", "source": "a1", "target": "a1" if method == "battle" else None})
        assert response["ok"]
        attack = next(e for e in response["game"]["events"] if e["kind"] == "attack")
        assert attack["target"] == expected
    assert engine.state.winner == 0
    expected_sin = 102 if method == "direct" else 101
    assert engine.state.players[1].sin == expected_sin
    for viewer in (0, 1):
        assert session.snapshot(viewer_idx=viewer)["game"]["totals"][0]["sin"] == expected_sin


def test_repeated_faith_effects_damage_and_source_removal():
    session = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    session.start_test_game({
        "initial_draw": False,
        "players": [
            {"deck": ["Sif"], "attack": ["Albero Sacro"], "artifacts": ["Radici", "Corteccia"]},
            {"deck": ["Muninn"]},
        ],
    })
    engine = session.engine
    player = engine.state.players[0]
    target = player.attack[0]
    roots, bark = player.artifacts[:2]
    # Radici already fired once at the beginning of the test turn.
    assert engine.faith_details(target) == [("Radici", 2)]
    runtime_cards._apply_effect(engine, 0, roots, [target], EffectSpec(action="increase_faith", amount=2))
    runtime_cards._apply_effect(engine, 0, bark, [target],
                                EffectSpec(action="increase_faith", amount=5, duration="until_source_leaves"))
    engine.take_damage(target, 4)
    engine.take_damage(target, 6)
    card = session._card(target)
    assert card["modifiers"]["faith"] == [
        ("Radici", 2), ("Radici", 2), ("Corteccia", 5), ("Danni ricevuti", -10)
    ]
    assert card["faith"] == card["base_faith"] - 1
    runtime_cards._move_uid_to_zone(engine, bark, "relicario", 0)
    assert session._card(target)["faith"] == card["faith"] - 5
    assert ("Corteccia", 5) not in session._card(target)["modifiers"]["faith"]


def test_surrender_is_distinct_from_normal_end():
    session = duel(["Sif"])
    result = session.action({"type": "surrender"})["game"]
    assert result["surrendered"] == 0
    assert result["winner"] == 1


def test_graveyard_top_and_covered_reliquary():
    session = duel(["Sif", "Muninn"])
    player = session.engine.state.players[0]
    player.graveyard.extend(player.hand)
    player.hand.clear()
    for covered in (False, True, False):
        session.engine.state.flags["deck_graveyard_merge_active"] = {"0": covered}
        for viewer in (0, 1):
            players = session.snapshot(viewer_idx=viewer)["game"]["players"]
            view = players[viewer]
            assert view["graveyard_acts_as_deck"] is covered
            assert len(view["graveyard"]) == 2
            if covered:
                assert all(card.get("hidden") and "name" not in card for card in view["graveyard"])
            else:
                assert view["graveyard"][-1]["name"] == "Muninn"


def test_online_portraits_and_badges_follow_seats():
    service = MultiplayerService(duel([]))
    service.profiles = {
        "guest": {"role": "player2", "avatar": 8, "badges": [4, 4, 17, -1, 21, 22]},
        "host": {"role": "player1", "avatar": 32, "badges": [60, 59, 1]},
    }
    for role, seat in (("player1", 0), ("player2", 1), ("spectator", 0)):
        players = service._snapshot_for_role(role)["game"]["players"]
        assert players[0]["index"] == seat
        assert [(p["avatar"], p["badges"]) for p in sorted(players, key=lambda p: p["index"])] == [
            (32, [59, 1]), (8, [4, 17, 21])
        ]


def test_draw_counts_and_rejected_attacks():
    session = duel([])
    assert not session.action({"type": "attack", "source": "a1", "target": "a3"})["ok"]
    assert not any(e["kind"] == "attack" for e in session.engine.table_events)
    session.engine.draw_cards(0, 1)
    view = session.snapshot(viewer_idx=1)["game"]["players"][1]
    assert view["draw_counts"] == {"deck": 1, "graveyard": 0}
    assert view["hand"][-1]["hidden"]


@pytest.mark.parametrize("spell", ["Cura", "Voragine"])
def test_achievement_records_use_starting_deck_and_final_zones(spell):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.start_test_game(dict(mode="local", initial_draw=False, players=[
        dict(hand=[spell], deck=["Sif", "Muninn"], attack=["Sif"]),
        dict(deck=["Sif", "Sif", "Thor"], attack=["Sif"])]))
    state = session.engine.state
    p, q = state.players
    assert session.snapshot()["game"]["records"] is None
    target = (p if spell == "Cura" else q).attack[0]
    assert session.action(dict(type="play", uid=p.hand[0], target=target))["ok"]
    p.excommunicated.extend(p.deck)
    p.deck.clear()
    state.winner = 0
    a, b = session.snapshot(viewer_idx=1)["game"]["records"]
    assert a["startingDeckSize"] == 2 and a["singletonDeck"] and a["singleRarity"]
    assert a["playedSpell"] and not b["playedSpell"]
    assert not b["singletonDeck"] and not b["singleRarity"]
    assert a["finalDeck"] == 0 and a["finalExcommunicated"] == 2
    assert b["finalDeck"] == 3 and b["finalGraveyard"] == len(q.graveyard)
