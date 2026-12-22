from pathlib import Path

from holywar.multiplayer.rating import LADDER, rating_change
from holywar.multiplayer.service import MultiplayerService
from holywar.web import WebGameSession


def test_rating_scale_and_losses():
    assert len(LADDER) == 18 and LADDER[0]["floor"] == 0
    assert LADDER[-1] == {"name": "Profeta", "floor": 1000}
    assert rating_change(0, 0, False, False, 0, 100)["after"] == 0
    assert rating_change(2500, 0, True, False, 1, 100)["after"] > 2500
    low = rating_change(100, 100, False, False, 30, 100)["delta"]
    high = rating_change(1000, 1000, False, False, 30, 100)["delta"]
    assert high < low < 0
    assert rating_change(1000, 1000, False, True, 30, 100)["delta"] == 3 * high
    assert rating_change(500, 900, True, False, 100, 10)["delta"] > rating_change(500, 200, True, False, 100, 10)["delta"]
    assert rating_change(500, 500, True, False, 100, 10)["delta"] > rating_change(500, 500, True, False, 100, 90)["delta"]


def test_surrender_keeps_sin_and_results_consistent_for_both_seats():
    s = WebGameSession(Path("holywar/data/cards.json"), seed=11)
    s.start_test_game({"initial_draw":False,"players":[{"deck":["Sif"]},{"deck":["Sif"]}]})
    s.mode = "online"
    service = MultiplayerService(s)
    service.match_ratings = [720, 300]
    s.engine.gain_sin(0, 15, source=1)
    s.engine.gain_sin(1, 41, source=0)
    s.engine.gain_sin(1, 21, source=0)
    assert s.action({"type":"surrender"},network_actor_idx=1)["ok"]
    for role, seat in (("player1",0),("player2",1),("spectator",0)):
        game = service._snapshot_for_role(role)["game"]
        a, b = game["players"][seat], game["players"][1-seat]
        assert a["sin"] == 15 and b["sin"] == 62
        assert a["rating"] == rating_change(720,300,True,False,62,15)
        assert b["rating"] == rating_change(300,720,False,True,15,62)
        if role != "spectator":
            assert game["records"][0]["hit"] == game["records"][1]["survived"] == 41
            assert game["totals"][0]["sin"] == 62


def test_lethal_damage_only_counts_as_dealt():
    s = WebGameSession(Path("holywar/data/cards.json"), seed=8)
    s.start_test_game({"initial_draw":False,"players":[{"deck":["Sif"]},{"deck":["Sif"]}]})
    s.engine.gain_sin(1, 23, source=0)
    s.engine.gain_sin(1, 79, source=0)
    assert s.engine.records[0]["hit"] == 79
    assert s.engine.records[1]["survived"] == 23
