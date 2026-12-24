"""Exercise the actual opponent evaluator and web session, without mocking moves."""
import json
from pathlib import Path

import pytest

from holywar.core.state import CardInstance
from holywar.web import WebGameSession


DATA = Path(__file__).resolve().parents[1] / "holywar/data"
STARTERS = json.loads((DATA / "premade_decks.json").read_text(encoding="utf-8"))["decks"]
for starter in STARTERS:
    starter["cards"] = [(card["name"], card["qty"]) for card in starter["cards"]]


@pytest.mark.parametrize("permanent,zone", [
    ("Cenote Sacro", "artifacts"),
    ("Sif", "attack"),
    ("Muninn", "defense"),
    ("Fiume dei Morti", "building"),
])
def test_custode_evaluates_occupied_field_in_preparation(permanent, zone):
    session = WebGameSession(DATA / "cards.json", seed=11)
    state = session.engine.state
    player, cpu = state.players
    for uid, name, owner in [("placed", permanent, 0), ("building", "Valhalla", 1)]:
        card = next(c for c in session.cards if c.name == name)
        state.instances[uid] = CardInstance(uid, card, owner, card.faith)
    if zone == "building":
        player.building = "placed"
    else:
        getattr(player, zone)[0] = "placed"
    cpu.hand = ["building"]
    state.active_player = 1
    assert state.phase == "preparation"
    result = session.ai_step()
    assert result["ok"], result["message"]
    assert cpu.building == "building"


@pytest.mark.parametrize("deck", [d["id"] for d in STARTERS])
def test_custode_can_finish_opening_with_starter(deck):
    session = WebGameSession(DATA / "cards.json", seed=42, autoload=False)
    opponent = next(d for d in STARTERS if d["id"] == deck)
    session.new_game({"mode": "ai"}, online_decks=(STARTERS[0], opponent))
    assert all(player.deck for player in session.engine.state.players)
    response = session.action({"type": "end_turn"})
    for _ in range(26):
        assert response["ok"], response["message"]
        if response["game"]["coin_toss"]["pending"]:
            return
        assert response["game"]["ai_pending"], response["game"].get("decision")
        response = session.ai_step()
    pytest.fail("Custode did not finish preparation")


def tactical_game():
    from holywar.core.engine import GameEngine, initial_match_flags
    from holywar.core.state import GameState, PlayerState
    from holywar.data.importer import load_cards_json

    cards = {card.name: card for card in load_cards_json(DATA / "cards.json")}
    players = [PlayerState.empty("CPU"), PlayerState.empty("Avversario")]
    engine = GameEngine(GameState(players, {}, 0, 3, "active", 2, flags=initial_match_flags()), seed=6)

    def put(side, zone, name="Seguace", strength=None, faith=None):
        from dataclasses import replace

        uid = "unit" + str(len(engine.state.instances))
        definition = replace(cards[name])
        if strength is not None:
            definition.strength = strength
        if faith is not None:
            definition.faith = faith
        engine.state.instances[uid] = CardInstance(uid, definition, side, definition.faith)
        row = getattr(players[side], zone)
        if None in row:
            row[row.index(None)] = uid
        else:
            row.append(uid)
        return uid

    for side in range(2):
        for _ in range(4):
            put(side, "deck", "Cura")
    return engine, put


def test_ai_takes_lethal_before_developing():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    put(0, "attack", strength=6)
    expensive = put(0, "hand", "Vishnu")
    engine.state.players[1].sin = 94
    choose_action(engine, 0, engine.rng)
    assert engine.state.winner == 0
    assert expensive in engine.state.players[0].hand


def test_ai_breaks_shield_with_weak_attacker_then_wins():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    strong = put(0, "attack", strength=10)
    weak = put(0, "attack", strength=1)
    engine.state.players[1].sin = 90
    engine.state.flags["attack_shield_turn"] = {"1": 3}
    choose_action(engine, 0, engine.rng)
    assert engine.state.instances[weak].exhausted
    assert not engine.state.instances[strong].exhausted
    choose_action(engine, 0, engine.rng)
    assert engine.state.winner == 0


def test_ai_uses_persephone_for_double_removal_without_touching_live_game_in_search():
    from copy import deepcopy
    from holywar.ai.simple_ai import _ranked_moves, choose_action

    engine, put = tactical_game()
    put(0, "attack", "Ade")
    put(0, "attack", "Persefone")
    targets = {put(1, "attack", faith=15), put(1, "artifacts", "Campana")}
    before = deepcopy(engine.state)
    initial_rng = engine.rng.getstate()
    ranked = _ranked_moves(engine, 0, engine.rng)
    assert ranked[0].kind == "activate"
    assert engine.state == before and not engine.table_events
    assert engine.rng.getstate() == initial_rng
    choose_action(engine, 0, engine.rng)
    assert targets.issubset(engine.state.players[1].graveyard)


def test_ai_holds_unusable_quick_card():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    heal = put(0, "hand", "Cura")
    assert choose_action(engine, 0, engine.rng, quick=[0]).message == "AI passa."
    assert engine.state.players[0].hand == [heal]


def test_ai_preserves_innate_before_other_cards_in_setup():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    engine.state.phase = "preparation"
    put(0, "hand", "Ame no Uzume")
    innate = put(0, "hand", "Danza degli spiriti")
    choose_action(engine, 0, engine.rng)
    assert innate in engine.state.flags["innate_active_uids"]["0"]


def test_ai_plans_three_attacks_to_win_through_shield_and_blocker():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    strong = put(0, "attack", strength=12)
    medium = put(0, "attack", strength=5)
    weak = put(0, "attack", strength=1)
    put(1, "attack", faith=5)
    engine.state.players[1].sin = 88
    engine.state.flags["attack_shield_turn"] = {"1": 3}
    for attacker in (weak, medium, strong):
        assert choose_action(engine, 0, engine.rng).ok
        assert engine.state.instances[attacker].exhausted
    assert engine.state.winner == 0


def test_ai_protects_attacker_from_visible_counterattack():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    put(0, "attack", strength=12, faith=5)
    expensive = put(1, "attack", strength=4, faith=12)
    killer = put(1, "attack", strength=5, faith=1)
    choose_action(engine, 0, engine.rng)
    assert killer in engine.state.players[1].graveyard
    assert expensive in engine.state.players[1].attack


def test_ai_ignores_hidden_cards_and_draw_order():
    from holywar.ai.simple_ai import _ranked_moves

    engine, put = tactical_game()
    put(0, "attack", strength=5)
    put(0, "deck", "Vishnu")
    put(1, "attack", faith=4)
    hidden = [put(1, zone, "Vishnu") for zone in ("hand", "deck", "white_deck")]
    expected = _ranked_moves(engine, 0, engine.rng)
    assert expected
    for uid in hidden:
        engine.state.instances[uid].definition.name = "Ade"
    engine.state.players[0].deck.reverse()
    assert _ranked_moves(engine, 0, engine.rng) == expected


def test_ai_compares_optional_effects_without_resolving_live_choice(monkeypatch):
    from holywar.ai.simple_ai import choose_pending_effect, runtime_cards

    engine, _ = tactical_game()
    engine.state.flags["_runtime_waiting_for_reveal"] = True

    def resolve(trial):
        if trial.state.flags["_runtime_choice_selected"] == "si":
            trial.state.players[0].sin += 20

    monkeypatch.setattr(runtime_cards, "resume_pending_effect", resolve)
    assert choose_pending_effect(engine, 0, ["si", "no"], 1, 1, "si") == "no"
    assert engine.state.players[0].sin == 0
    assert engine.state.flags["_runtime_waiting_for_reveal"]


def test_quick_heal_moves_to_the_unit_that_would_die():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    engine.state.active_player = 1
    safe = put(0, "attack", strength=2, faith=14)
    threatened = put(0, "attack", strength=10, faith=4)
    put(0, "hand", "Cura")
    put(1, "attack", strength=6, faith=8)
    assert choose_action(engine, 0, engine.rng, quick=[0]).ok
    assert engine.state.instances[safe].current_faith == 14
    assert engine.state.instances[threatened].current_faith == 9


def test_ai_chooses_both_targets_of_an_exchange():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    engine.state.active_player = 1
    keep = put(0, "attack", strength=10, faith=15)
    sacrifice = put(0, "attack", strength=1, faith=1)
    put(1, "attack", strength=1, faith=1)
    threat = put(1, "attack", strength=12, faith=15)
    put(0, "hand", "Il mondo dietro il vetro")
    assert choose_action(engine, 0, engine.rng, quick=[0]).ok
    assert keep in engine.state.players[0].attack
    assert sacrifice in engine.state.players[0].excommunicated
    assert threat in engine.state.players[1].excommunicated


@pytest.mark.parametrize("seen_wipe", [False, True])
def test_ai_keeps_a_reserve_after_public_mass_removal(seen_wipe):
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    for _ in range(2):
        uid = put(0, "attack", strength=6, faith=8)
        engine.state.instances[uid].exhausted = True
    reserve = put(0, "hand", strength=2, faith=3)
    if seen_wipe:
        put(1, "graveyard", "Ragnarok")
    assert choose_action(engine, 0, engine.rng).ok
    assert (reserve in engine.state.players[0].hand) == seen_wipe


def test_ai_focuses_killable_unit_instead_of_hit_on_huge_wall():
    from holywar.ai.simple_ai import choose_action

    engine, put = tactical_game()
    put(0, "attack", strength=3, faith=10)
    wall = put(1, "attack", strength=1, faith=700)
    target = put(1, "attack", strength=1, faith=5)
    assert choose_action(engine, 0, engine.rng).ok
    assert engine.state.instances[wall].current_faith == 700
    assert engine.state.instances[target].current_faith == 2


@pytest.mark.parametrize("hand,goal", [
    (("Seth", "Anubi"), "Osiride"),
    (("Nun", "Ra"), "Ra"),
    (("Loki", "Fenrir"), "Fenrir"),
])
def test_deck_sequence_reaches_payoff_via_engine(hand, goal, monkeypatch):
    from holywar.ai import simple_ai

    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    engine, put = tactical_game()
    if goal == "Osiride":
        put(0, "deck", goal)
    for name in hand:
        put(0, "hand", name)
    player = engine.state.players[0]
    for _ in range(6):
        result = simple_ai.choose_action(engine, 0, engine.rng)
        assert result.ok
        if goal in [engine.state.instances[u].definition.name for u in player.attack if u]:
            return
    pytest.fail(f"Combo did not summon {goal}")


def test_deck_plan_builds_altar_before_spending_seal(monkeypatch):
    from holywar.ai import simple_ai

    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    engine, put = tactical_game()
    put(0, "hand", "Primo Sigillo")
    altar = put(0, "hand", "Altare dei Sette Sigilli")
    assert simple_ai.choose_action(engine, 0, engine.rng).ok
    assert engine.state.players[0].building == altar
    assert simple_ai.choose_action(engine, 0, engine.rng).ok
    assert simple_ai.runtime_cards.get_player_counter(engine, 0, "sigilli") == 3


def test_deck_plan_can_be_disabled_and_never_overrides_lethal(monkeypatch):
    from holywar.ai import simple_ai

    engine, put = tactical_game()
    put(0, "hand", "Nun")
    put(0, "hand", "Seth")
    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", False)
    assert simple_ai._ranked_moves(engine, 0, engine.rng)[0].hand_index == 1
    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    assert simple_ai._ranked_moves(engine, 0, engine.rng)[0].hand_index == 0
    put(0, "attack", strength=6)
    engine.state.players[1].sin = 94
    simple_ai.choose_action(engine, 0, engine.rng)
    assert engine.state.winner == 0


def test_quick_pact_summons_enkidu_behind_gilgamesh_in_second_column(monkeypatch):
    from holywar.ai import simple_ai

    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    engine, put = tactical_game()
    put(0, "attack")
    hero = put(0, "attack", "Gilgamesh")
    protector = put(0, "hand", "Enkidu")
    put(0, "hand", "Patto dei compagni")
    engine.state.active_player = 1

    def default_slot(owner, uid, slots):
        return slots[0]

    engine.choose_summon_slot = default_slot
    assert simple_ai.choose_action(engine, 0, engine.rng, quick=[1]).ok
    assert engine.choose_summon_slot is default_slot
    assert engine.state.players[0].defense[1] == protector
    assert engine.get_effective_strength(hero) == 14


def test_ai_advances_hanuman_to_exile_and_summon_sita(monkeypatch):
    from holywar.ai import simple_ai

    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    engine, put = tactical_game()
    player, enemy = engine.state.players
    put(0, "attack")
    bridge = put(0, "deck", "Ponte verso Lanka")
    player.deck.remove(bridge)
    player.building = bridge
    sita = put(0, "deck", "Sita")
    hanuman = put(0, "hand", "Hanuman, eroe Vanara")
    threat = put(1, "attack", strength=13, faith=30)
    assert simple_ai.choose_action(engine, 0, engine.rng).ok
    assert hanuman in player.defense
    assert simple_ai.choose_action(engine, 0, engine.rng).ok
    assert hanuman in player.attack and sita in player.attack
    assert threat in enemy.excommunicated


def test_ai_summons_persephone_with_seed_and_demeter(monkeypatch):
    from holywar.ai import simple_ai

    monkeypatch.setattr(simple_ai, "USE_DECK_PLANS", True)
    engine, put = tactical_game()
    demeter = put(0, "attack", "Demetra")
    seed = put(0, "hand", "Seme di melagrana")
    persephone = put(0, "deck", "Persefone")
    put(1, "attack", strength=13, faith=30)
    initial = engine.get_effective_strength(demeter)
    for _ in range(2):
        assert simple_ai.choose_action(engine, 0, engine.rng).ok
    assert persephone in engine.state.players[0].attack
    assert seed in engine.state.players[0].graveyard
    assert engine.get_effective_strength(demeter) == initial + 5


def test_covered_graveyards_reveal_neither_enemy_cards_nor_next_draw():
    from holywar.ai.simple_ai import _sandbox, _ranked_moves

    engine, put = tactical_game()
    p, q = engine.state.players
    put(0, "attack", strength=6)
    put(1, "attack", faith=5)
    put(0, "hand", "Concentrazione")
    put(0, "graveyard", "Thor")
    hidden = put(1, "graveyard", "Ragnarok")
    for player in (p, q):
        player.graveyard.extend(player.deck)
        player.deck.clear()
    engine.state.flags["deck_graveyard_merge_active"] = {"0": True, "1": True}

    before = _sandbox(engine, 0, mask=True)
    assert before.state.instances[hidden].effect_name == "Carta coperta"
    expected = _ranked_moves(engine, 0, engine.rng)
    assert expected
    engine.state.instances[hidden].definition.name = "Vishnu"
    p.graveyard.reverse()
    q.graveyard.reverse()
    after = _sandbox(engine, 0, mask=True)
    assert before.state.players == after.state.players
    assert _ranked_moves(engine, 0, engine.rng) == expected


@pytest.mark.parametrize("side", [0, 1])
def test_preparation_isolates_scripted_damage_and_enemy_cost_aura(side):
    from holywar.core.card_play import hand_play_cost

    engine, put = tactical_game()
    state = engine.state
    state.active_player = side
    state.phase = "preparation"
    state.preparation_turns_done = side
    player, enemy = state.players[side], state.players[1 - side]
    player.inspiration = 50
    victim = put(1 - side, "attack", faith=12)
    enemy.building = put(1 - side, "deck", "Sfinge")
    enemy.deck.remove(enemy.building)
    first = put(side, "hand", "Persefone")
    put(side, "hand", "Fromboliere")
    put(side, "hand", "Missionario")
    cost = hand_play_cost(engine, side, 0, state.instances[first])
    assert cost == state.instances[first].definition.faith
    assert engine.play_card(side, 0, "a1").ok
    assert state.instances[victim].current_faith == 12
    assert engine.play_card(side, 0, "a2").ok
    assert enemy.sin == 0
    assert not engine.play_card(side, 0, "a3").ok
    assert enemy.attack[2] is None

    state.phase = "active"
    second = put(side, "hand", "Persefone")
    assert hand_play_cost(engine, side, 1, state.instances[second]) == cost * 2
    assert engine.play_card(side, 1, "a3").ok
    assert state.instances[victim].current_faith == 7
