from pathlib import Path

from holywar.web import WebGameSession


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
