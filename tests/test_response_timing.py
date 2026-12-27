from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest

from holywar.core.timing import response_event, SPELL_TYPES
from holywar.web import WebGameSession, runtime_cards


def duel(first, second, **settings):
    game = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    game.start_test_game(dict(mode="local", initial_draw=False,
                              players=[dict(deck=["Sif"], **p) for p in (first, second)], **settings))
    return game, *game.engine.state.players


def play(game, uid, **kwargs):
    result = game.action(dict(type="play", uid=uid, **kwargs))
    assert result["ok"], result["message"]
    return result["game"]["chain"]


def test_catalogue_hand_timing_is_exhaustive():
    game, _, _ = duel({}, {})
    expected = {
        "attack": {"Muraglia", "Rimbalzo contro il muro", "Casa dei pipistrelli",
                   "Gomito del corridoio", "Tregua armata"},
        "spell": {"Barriera Magica", "Barriera Magica Celestiale"},
        "saint": {"Proibizione Naturale", "Proibizione Cristiana", "Proibizione Egizia", "Proibizione di Ph"},
        "destroy": {"Conto in sospeso"}, "before_destroy": {"Moribondo"},
        "target": {"Ripiegamento"}, "curse": {"Sale sulla soglia"}, "sin": {"Riflusso del Karma"},
        "summon": {"Pietra all’ingresso di Yomi"}, "discard": {"Sacrificio del Tempo"},
    }
    found = {}
    manual = set()
    for card in game.cards:
        script = runtime_cards.get_script(card.name)
        if card.card_type.lower() not in SPELL_TYPES and not script.play_requirements.get("allow_quick_play_out_of_turn"):
            continue
        event = response_event(script)
        if event:
            found.setdefault(event, set()).add(card.name)
        if not event or script.chain_mode == "both":
            assert script.can_play_from_hand and script.on_play_actions
            manual.add(card.name)
    assert found == expected
    assert manual & set.union(*found.values()) == {"Muraglia", "Riflusso del Karma"}
    assert len(manual) == 317


def test_attack_filters_hand_and_stale_answers():
    game, attacker, defender = duel({"attack":["Guerriero Santificato", "Sif"]},
        {"hand":["Casa dei pipistrelli", "Muraglia", "Cura", "Pietre Pesanti", "Conto in sospeso", "Gomito del corridoio"]})
    first = game.action({"type":"attack", "source":"a1"})["game"]["chain"]
    assert first["quick_cards"] == defender.hand[:2]
    assert not game.action({"type":"play", "uid":defender.hand[2]})["ok"]
    second = play(game, defender.hand[0], chain_id=first["id"])
    assert second["quick_cards"] == defender.hand[:1]
    assert not game.action({"type":"chain_pass", "chain_id":first["id"]})["ok"]
    game.action({"type":"chain_pass", "chain_id":second["id"]})
    assert defender.sin == 0
    assert not game.action({"type":"attack","source":"a2"})["game"]["chain"]["active"]
    assert defender.sin > 0


@pytest.mark.parametrize("name", ["Proibizione Cristiana", "Proibizione di Ph",
                                   "Proibizione Egizia", "Proibizione Naturale"])
def test_prohibition_stops_the_specific_activation(name):
    game, actor, defender = duel({"attack":["Sif"]}, {"hand":[name, "Preghiera"]})
    uid = actor.attack[0]
    before = game.engine.state.instances[uid].current_faith
    chain = game.action({"type":"activate", "source":"a1", "target":"a1"})["game"]["chain"]
    assert chain["quick_cards"] == [defender.hand[0]]
    assert not play(game, defender.hand[0])["active"]
    assert game.engine.state.instances[uid].current_faith == before
    assert not game.engine.can_activate_once_per_turn(uid)


def test_destruction_prevention_and_aftermath_are_distinct():
    game, caster, victim = duel({"hand":["Tempesta"]}, {"attack":["Sif"], "hand":["Moribondo","Conto in sospeso"]})
    uid = victim.attack[0]
    game.engine.state.instances[uid].current_faith = 2
    save, after = victim.hand
    assert play(game, caster.hand[0])["quick_cards"] == [save]
    assert not play(game, save)["active"]
    assert victim.hand == [after] and victim.excommunicated == [save] and victim.attack[0] == uid
    assert game.engine.state.instances[uid].current_faith == 1


def test_destruction_only_after_enemy_effect():
    game, caster, victim = duel({"hand":["Tempesta"]}, {"attack":["Sif"], "hand":["Conto in sospeso"]})
    uid = victim.attack[0]
    game.engine.state.instances[uid].current_faith = 2
    assert play(game, caster.hand[0])["event"] == "destroy"
    play(game, victim.hand[0])
    assert uid in victim.graveyard and caster.sin == 4


def test_targeting_does_not_trigger_on_preview_or_area_damage():
    game, caster, victim = duel({"hand":["Piaga: Morte dei Primogeniti"]},
                                 {"attack":["Sif"],"hand":["Ripiegamento"]})
    uid = victim.attack[0]
    game.play_options({"uid":caster.hand[0]})
    assert not game.chain_active
    assert play(game, caster.hand[0], target=uid)["event"] == "target"
    play(game, victim.hand[0])
    assert uid in victim.hand and uid not in victim.graveyard
    game, caster, victim = duel({"hand":["Tempesta"]}, {"attack":["Sif"],"hand":["Ripiegamento"]})
    assert not play(game, caster.hand[0])["active"]


def test_graveyard_summon_and_discard_have_specific_prompts():
    game, p, q = duel({"hand":["Ritorno Infame"], "graveyard":["Sif"]},
                      {"hand":["Pietra all’ingresso di Yomi"]})
    uid = p.graveyard[0]
    assert play(game, p.hand[0], target=uid)["event"] == "summon"
    play(game, q.hand[0])
    assert uid not in p.attack + p.defense
    game, p, q = duel({"hand":["Meditazione","Sacrificio del Tempo"]}, {})
    spell, discarded = p.hand
    assert play(game, spell, target=discarded)["quick_cards"] == [discarded]
    assert discarded in p.graveyard
    game.action({"type":"chain_pass"})
    assert not game.chain_active


def test_manual_online_cast_with_chain_off_can_still_be_countered():
    game, p, q = duel({"hand":["Barriera Magica"]}, {"hand":["Pietre Pesanti","Piaga Ignota","Sif"]})
    game.mode = "online"
    game.action({"type":"set_chain","enabled":False}, network_actor_idx=1)
    spell, plague, saint = q.hand
    for uid in (plague, saint):
        assert not game.action({"type":"play","uid":uid}, network_actor_idx=1)["ok"]
    assert game.action({"type":"play","uid":spell}, network_actor_idx=1)["game"]["chain"]["active"]
    assert game.action({"type":"play","uid":p.hand[0]}, network_actor_idx=0)["ok"]
    assert not game.chain_active and spell in q.graveyard and q.hand == [plague, saint]


def test_waiting_host_move_yields_to_manual_shield_without_sleep(monkeypatch):
    game, p, q = duel({"attack":["Guerriero Santificato"]}, {"hand":["Muraglia"]})
    game.mode = "online"
    registered = Event()

    class Tickets(set):
        def add(self, item):
            super().add(item)
            registered.set()

    monkeypatch.setattr(game, "_manual_queue", Tickets())
    with ThreadPoolExecutor(2) as pool:
        with game.lock:
            attack = pool.submit(game.action, {"type":"attack","source":"a1"}, network_actor_idx=0)
            shield = pool.submit(game.action, {"type":"play","uid":q.hand[0]}, network_actor_idx=1)
            assert registered.wait(2)
        assert shield.result(timeout=3)["ok"] and attack.result(timeout=3)["ok"]
    assert q.sin == 0 and not q.hand and not game.chain_active


def test_mirror_only_when_sin_is_about_to_be_gained():
    game, p, q = duel({"attack":["Guerriero Santificato"]}, {"hand":["Riflusso del Karma"]})
    chain = game.action({"type":"attack","source":"a1"})["game"]["chain"]
    assert chain["event"] == "sin" and q.sin == 0
    play(game, q.hand[0])
    assert p.sin == q.sin == 3


@pytest.mark.parametrize("mode", ["manual", "reaction", "both"])
def test_edit_chain_mode(monkeypatch, mode):
    game, actor, defender = duel({"attack":["Guerriero Santificato"]}, {"hand":["Muraglia"]})
    script = runtime_cards.get_script("Muraglia")
    monkeypatch.setattr(script, "chain_mode", mode)
    uid = defender.hand[0]
    assert game._card(uid, hand_owner=1)["manual_quick"] == (mode != "reaction")
    chain = game.action({"type":"attack", "source":"a1"})["game"]["chain"]
    assert bool(chain["active"]) == (mode != "manual")


@pytest.mark.parametrize("name", ["Casa dei pipistrelli", "Barriera Magica"])
def test_prepared_manual_response(monkeypatch, name):
    game, actor, defender = duel({"attack":["Guerriero Santificato"], "hand":["Preghiera"]}, {"hand":[name]})
    game.mode = "online"
    monkeypatch.setattr(runtime_cards.get_script(name), "chain_mode", "manual")
    uid = defender.hand[0]
    game.action({"type":"set_chain","enabled":False}, network_actor_idx=1)
    assert game.action({"type":"play","uid":uid}, network_actor_idx=1)["ok"]
    assert uid not in defender.graveyard
    move = {"type":"attack", "source":"a1"} if name.startswith("Casa") else {"type":"play","uid":actor.hand[0]}
    assert game.action(move, network_actor_idx=0)["ok"]
    assert not game.chain_active and uid in defender.graveyard
