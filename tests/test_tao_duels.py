import json
from pathlib import Path

import pytest

from holywar.web import WebGameSession
from holywar.effects.runtime import runtime_cards

CARDS = Path("holywar/data/cards.json")
TAO = {c["name"]: c["card_type"] for c in json.loads(CARDS.read_text(encoding="utf8")) if c["expansion"] == "TAO-1"}
EIGHT = ["Lu Dongbin", "He Xian'gu", "Li Tieguai", "Han Xiangzi", "Lan Caihe", "Zhang Guolao", "Cao Guojiu", "Zhongli Quan"]


def duel(hand, enemy=None, **extra):
    session = WebGameSession(CARDS, seed=11)
    session.start_test_game({"initial_draw": False, "players": [
        {"deck": ["Muninn", "Sif", "Lu Dongbin", "Cura", "Han Xiangzi"], "hand": hand, **extra},
        {"deck": ["Sif", "Cura", "Muninn"], "attack": ["Sif"], "hand": ["Sif", "Cura"], **(enemy or {})}
    ]})
    engine = session.engine
    player, rival = engine.state.players
    return session, engine, player, rival


def finish(session, result):
    for _ in range(15):
        assert result["ok"], result["message"]
        decision = result["game"]["decision"]
        if not decision:
            return
        answer = [o["value"] for o in decision["options"][:max(1, decision["minimum"])]]
        result = session.resolve_decision({"id": decision["id"], "answer": answer if decision["maximum"] > 1 else answer[0]})
    pytest.fail("Scelta ripetuta")


@pytest.mark.parametrize("name", TAO)
def test_tao_duel(name):
    session, engine, p, q = duel([name, "Han Xiangzi", "Cura"], attack=["Li Tieguai", "Lan Caihe"],
        graveyard=["He Xian'gu", "Zhang Guolao", "Terra", "Cura"], enemy={"artifacts": ["Terra"]})
    p.sin = 30
    uid = p.hand[0]
    steps = session.play_options({"uid": uid})["steps"]
    targets = {s["action_index"]: ",".join(o["value"] for o in s["candidates"][:s["maximum"]]) for s in steps}
    target = "seq:" + ";;".join(f"{i}={v}" for i, v in targets.items()) if targets else ""
    if TAO[name] == "Santo":
        target = "a3" + ("|effect:" + target if target else "")
    finish(session, session.action({"type": "play", "uid": uid, "target": target}))
    assert uid not in p.hand
    for player in [p, q]:
        cards = [v for v in player.attack + player.defense + player.artifacts + [player.building] + player.hand + player.deck + player.graveyard + player.excommunicated if v]
        assert len(cards) == len(set(cards))
    assert not any("non implementat" in log.lower() for log in engine.state.logs)

def play(s, target=""):
    return s.action({"type": "play", "uid": s.engine.state.players[0].hand[0], "target": target})


def answer(s, result, choice):
    return s.resolve_decision({"id": result["game"]["decision"]["id"], "answer": choice})


@pytest.mark.parametrize("mine,theirs", [(True, False), (False, True), (False, False)])
def test_collasso_missing_building(mine, theirs):
    building = ["Altare delle Otto Reliquie"]
    s, e, p, q = duel(["Collasso"], building=building if mine else [],
                      enemy={"building": building if theirs else []})
    assert not s.snapshot()["game"]["players"][0]["hand"][0]["play_ready"]
    assert s._quick_hand_indexes(0) == []
    assert not play(s)["ok"]
    assert not e.quick_play(0, 0, None).ok
    assert len(p.hand) == 1


def test_collasso_separate_owners():
    field = {"building": ["Altare delle Otto Reliquie"], "artifacts": ["Acqua", "Terra"]}
    s, e, p, q = duel(["Collasso"], enemy=field, **field)
    s.mode = "local"
    r = play(s)
    for seat, player in enumerate([p, q]):
        d = r["game"]["decision"]
        assert d["player_index"] == seat
        assert [o["value"] for o in d["options"]] == player.artifacts[:2]
        r = answer(s, r, player.artifacts[seat])
    assert not p.artifacts[0] and p.artifacts[1] and q.artifacts[0] and not q.artifacts[1]
    assert e.records[0]["ownDestroyed"] == e.records[0]["enemyDestroyed"] == 1


def test_ritual_recovers_then_discards_one():
    s, e, p, _ = duel(["Rituale Sepolcrale", "Cura"], graveyard=["Sif", "Muninn", "Terra"])
    spell, other = p.hand
    saint = p.graveyard[0]
    assert not play(s, ",".join(p.graveyard[:2]))["ok"]
    result = play(s, saint)
    d = result["game"]["decision"]
    assert d["minimum"] == d["maximum"] == 1
    assert {o["value"] for o in d["options"]} == {other, saint}
    assert not answer(s, result, [saint, other])["ok"]
    assert answer(s, result, other)["ok"]
    assert p.hand == [saint] and p.graveyard[-1] == other and spell in p.graveyard


@pytest.mark.parametrize("n", [0, 1, 2, 3])
def test_zhongli_across_zones(n):
    s, e, p, q = duel([EIGHT[7], EIGHT[0]], attack=EIGHT[1:3], graveyard=EIGHT[3:7]+["Sif"])
    p.sin = 31
    step, = s.play_options({"uid": p.hand[0], "placement": "a3"})["steps"]
    assert (step["minimum"], step["maximum"], len(step["candidates"])) == (0, 2, 4)
    selected = p.graveyard[:n]
    result = play(s, "a3|effect:seq:0=" + ",".join(selected))
    if n > 2:
        assert not result["ok"] and not p.attack[2] and q.sin == 0
    else:
        assert result["ok"] and p.attack[2] and (p.sin, q.sin) == (11, 20)
        assert p.hand[1:] == selected


def test_zhongli_duplicates_do_not_count():
    s, e, p, q = duel(["Zhongli Quan"], graveyard=EIGHT[:6]+[EIGHT[0]])
    assert play(s, "a2")["ok"]
    assert q.sin == 0 and not p.hand


@pytest.mark.parametrize("name,cost,token", [
    ("Campana del Vuoto Centrale", 2, "r1"), ("Tempio del Grande Equilibrio", 3, "b")
])
def test_counter_cost_leaves_effect_live(name, cost, token):
    s, e, p, q = duel([name])
    uid = p.hand[0]
    finish(s, play(s))
    assert not runtime_cards.can_activate(e, 0, uid)[0]
    e.state.instances[uid].blessed.append(f"campana_counter:{cost}")
    finish(s, s.action({"type": "activate", "source": token}))
    assert "campana_counter:0" in e.state.instances[uid].blessed
    assert len(p.hand) == len(q.hand) == 1 and len(q.deck) == 3


@pytest.mark.parametrize("cost,option", [(2, "hand"), (5, "summon")])
def test_borraccia(cost, option):
    s, e, p, _ = duel(["Borraccia di Li Tieguai"], graveyard=["Lu Dongbin", "Lan Caihe"])
    uid, target = p.hand[0], p.graveyard[1]
    finish(s, play(s))
    e.state.instances[uid].blessed.append(f"campana_counter:{cost}")
    r = answer(s, s.action({"type":"activate","source":"r1"}), option)
    r = answer(s, r, target)
    if cost == 5:
        assert r["game"]["decision"]["kind"] == "summon_slot"
        assert not answer(s,r,"a4")["ok"]
        assert answer(s,r,"a3")["ok"] and p.attack[2] == target
    else:
        assert target in p.hand
    assert "campana_counter:0" in e.state.instances[uid].blessed


def test_li_prevents_before_graveyard_and_sin():
    _, e, p, _ = duel(["Cura"], attack=["Li Tieguai","Lu Dongbin"])
    source, target = p.attack[:2]
    strength = e.get_effective_strength(source)
    e.destroy_saint_by_uid(0,target,cause="effect")
    assert target in p.attack and target not in p.graveyard and p.sin == 0
    assert e.get_effective_strength(source) == strength - 1
    e.choose_protection = lambda *_: False
    e.destroy_saint_by_uid(0,target,cause="effect")
    assert target in p.graveyard


def test_cao_distinct_threshold():
    s, e, p, q = duel(["Sentiero dei Due Flussi"], enemy={"attack": ["Cao Guojiu", "Lan Caihe", "Lu Dongbin"], "defense": ["Han Xiangzi"]})
    assert not play(s)["ok"] and not q.sin
    q.defense[0] = None
    assert play(s)["ok"] and q.sin == 3


def test_giudizio_counts_distinct_ba_xian_in_multiple_zones():
    s, e, p, q = duel(["Giudizio delle Otto Tracce", "Lu Dongbin"], graveyard=["He Xian'gu", "Lu Dongbin"],
                      attack=["Sif"], enemy={"artifacts":["Terra"],"building":["Altare delle Otto Reliquie"]})
    p.sin = 30
    r = play(s)
    d = r["game"]["decision"]
    assert d["minimum"] == d["maximum"] == 2
    finish(s, r)
    assert (p.sin, q.sin) == (24,14)
    assert e.records[0]["enemyDestroyed"] == 2


@pytest.mark.parametrize("name,result", [
    ("Sigillo di Yin e Yang",(19,3)), ("Bilancia dei Diecimila Esseri",(22,4)),
    ("Guardiana dello Yang",(22,4)), ("Guardiano dello Yin",(21,3))
])
def test_resources_in_combination(name,result):
    s, e, p, q = duel([name,"Sentiero dei Due Flussi"])
    p.sin = 25
    finish(s,play(s,"a1" if TAO[name]=="Santo" else ""))
    finish(s,play(s))
    e.draw_cards(1,1)
    assert (p.sin,q.sin) == result


def test_lan_after_nested_han():
    s, e, p, _ = duel(["Lan Caihe", "Sif"], deck=["Muninn", "Sif", "Cura", "Han Xiangzi"])
    uid = p.hand[0]
    finish(s, play(s, "a1"))
    strength = e.get_effective_strength(uid)
    finish(s, s.action(dict(type="activate", source="a1")))
    assert e.get_effective_strength(uid) == strength + 3
    assert p.attack[1] and not e.state.flags.get("_runtime_parents")


def test_seal_direct_attack():
    s, e, p, q = duel(["Sigillo di Yin e Yang"], attack=["Lu Dongbin"], enemy={"attack":[]})
    p.sin = 30
    finish(s, play(s))
    assert e.attack(0, 0, None).ok
    assert p.sin == 30 - q.sin and q.sin > 0


def test_seal_balance_path():
    s, e, p, q = duel(["Sigillo di Yin e Yang", "Bilancia dei Diecimila Esseri", "Sentiero dei Due Flussi"])
    p.sin = 10
    for _ in range(3):
        assert e.play_card(0, 0).ok
    assert (p.sin, q.sin) == (0, 11)


@pytest.mark.parametrize("name, expected", [
    ("Cielo e Abisso", (2, 1, 3, 3)),
    ("Debito degli Eccessi", (1, 2, 5, 2)),
])
def test_discard_from_hand(name, expected):
    s, e, p, q = duel([name, "Sif"])
    finish(s, play(s))
    assert tuple(map(len, (p.hand, q.hand, p.deck, q.deck))) == expected
