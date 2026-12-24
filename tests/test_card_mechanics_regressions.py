from pathlib import Path
from dataclasses import replace

import pytest

from holywar.core.engine import GameEngine
from holywar.core.state import CardInstance, GameState, PlayerState
from holywar.data.importer import load_cards_json
from holywar.effects.runtime import ActionSpec, EffectSpec, TargetSpec, runtime_cards
from holywar.web import WebGameSession


CARDS = {card.name: card for card in load_cards_json(Path("holywar/data/cards.json"))}


def game(*names: str) -> GameEngine:
    instances = {
        f"c{i}": CardInstance(f"c{i}", CARDS[name], 0, CARDS[name].faith)
        for i, name in enumerate(names)
    }
    return GameEngine(GameState(
        players=[PlayerState.empty("P1"), PlayerState.empty("P2")],
        instances=instances, active_player=0, turn_number=1, phase="main",
    ))


def test_cura_rapida_heals_exactly_two_distinct_friendly_saints() -> None:
    engine = game("Cura Rapida", "Sif", "Han Xiangzi", "Muninn")
    p = engine.state.players[0]
    p.hand = ["c0"]
    p.attack = ["c1", "c2", "c3"]
    before = {uid: engine.state.instances[uid].current_faith for uid in p.attack}
    for invalid in ("c1", "c1,c1"):
        assert not runtime_cards.can_play(engine, 0, "c0", target=invalid)[0]
    assert engine.play_card(0, 0, "c1,c2").ok
    assert engine.state.instances["c1"].current_faith == before["c1"] + 3
    assert engine.state.instances["c2"].current_faith == before["c2"] + 3
    assert engine.state.instances["c3"].current_faith == before["c3"]


def test_manual_targets_reject_enemy_and_wrong_zone_uids() -> None:
    engine = game("Cura Rapida", "Sif", "Han Xiangzi", "Muninn")
    p, enemy = engine.state.players
    p.hand = ["c0", "c3"]
    p.attack[0] = "c1"
    enemy.attack[0] = "c2"
    engine.state.instances["c2"].owner = 1
    assert not runtime_cards.can_play(engine, 0, "c0", target="c1,c2")[0]
    assert not runtime_cards.can_play(engine, 0, "c0", target="c1,c3")[0]


def test_cenote_has_one_selection_and_uses_current_faith_once() -> None:
    engine = game("Cenote Sacro", "Sif", "Muninn")
    p = engine.state.players[0]
    p.artifacts[0] = "c0"
    p.attack[:2] = ["c1", "c2"]
    p.sin = 30
    engine.state.instances["c1"].current_faith = 9
    session = WebGameSession.__new__(WebGameSession)
    session.engine = engine
    script = runtime_cards.get_script("Cenote Sacro")
    assert len(session._manual_action_steps("c0", 0, script.on_activate_actions, "on_activate")) == 1
    assert engine.activate_ability(0, "r1", "seq:0=c1").ok
    expected = 30 + CARDS["Sif"].faith - 9
    assert p.sin == expected
    assert "c1" in p.graveyard
    assert "c2" in p.attack
    engine.activate_ability(0, "r1", "c2")
    assert "c2" in p.attack
    assert p.sin == expected


def test_cenote_does_not_remove_sin_when_destruction_is_prevented() -> None:
    engine = game("Cenote Sacro", "Sif")
    p = engine.state.players[0]
    p.artifacts[0], p.attack[0], p.sin = "c0", "c1", 30
    engine.state.instances["c1"].blessed.append("moribondo_shield")
    assert engine.activate_ability(0, "r1", "c1").ok
    assert p.sin == 30
    assert p.attack[0] == "c1"


@pytest.mark.parametrize("saint", ["Sif", "Han Xiangzi", "Gub-ner Antico"])
def test_vasi_canopi_revives_only_equipped_saint_without_effects(saint: str) -> None:
    engine = game("Vasi Canopi", saint, "Muninn")
    p = engine.state.players[0]
    p.hand, p.attack[:2] = ["c0"], ["c1", "c2"]
    assert engine.play_card(0, 0, "c1").ok
    assert "c0" not in p.graveyard
    assert "c0" not in p.artifacts
    # Also exercise restoring a match with a blessing attached outside board slots.
    engine = GameEngine(GameState.from_dict(engine.state.to_dict()))
    p = engine.state.players[0]
    engine.destroy_saint_by_uid(0, "c2", cause="battle")
    assert "c2" in p.graveyard
    assert "equipped_to:c1" in engine.state.instances["c0"].blessed
    engine.destroy_saint_by_uid(0, "c1", cause="battle")
    assert "c1" in p.attack + p.defense
    assert "c1" not in p.graveyard
    assert "c0" in p.graveyard
    assert not engine.state.instances["c0"].blessed
    assert engine.state.instances["c1"].current_faith == CARDS[saint].faith
    assert "silenced" in engine.state.instances["c1"].cursed
    assert not engine.state.flags.get("_runtime_waiting_for_reveal")
    assert not engine.activate_ability(0, "c1", "c1").ok
    engine.destroy_saint_by_uid(0, "c1", cause="battle")
    assert "c1" in p.graveyard
    assert "silenced" not in engine.state.instances["c1"].cursed


def test_equipped_blessing_is_discarded_when_host_leaves_without_defeat() -> None:
    engine = game("Vasi Canopi", "Sif")
    p = engine.state.players[0]
    p.hand, p.attack[0] = ["c0"], "c1"
    assert engine.play_card(0, 0, "c1").ok
    assert engine.move_board_card_to_hand(0, "c1")
    assert "c0" in p.graveyard
    assert "c1" in p.hand
    assert not engine.state.instances["c0"].blessed


def test_mela_del_peccato_death_triggers_survive_equipment_cleanup() -> None:
    engine = game("Mela del Peccato", "Sif")
    p = engine.state.players[0]
    p.hand, p.attack[0], p.sin = ["c0"], "c1", 0
    assert engine.play_card(0, 0, "c1").ok
    engine.destroy_saint_by_uid(0, "c1", cause="effect")
    assert p.sin == 2 * CARDS["Sif"].faith
    assert "c0" in p.excommunicated
    assert "c0" not in p.graveyard


def test_scambio_dei_pesi_selects_each_saint_once_and_applies_both_stats() -> None:
    engine = game("Scambio dei Pesi", "Sif", "Han Xiangzi")
    p, enemy = engine.state.players
    p.hand, p.attack[0], enemy.attack[0] = ["c0"], "c1", "c2"
    engine.state.instances["c2"].owner = 1
    engine.state.instances["c2"].current_faith = 10
    session = WebGameSession.__new__(WebGameSession)
    session.engine = engine
    script = runtime_cards.get_script("Scambio dei Pesi")
    steps = session._manual_action_steps("c0", 0, script.on_play_actions, "on_play")
    assert len(steps) == 2
    friendly_strength = engine.get_effective_strength("c1")
    enemy_strength = engine.get_effective_strength("c2")
    assert engine.play_card(0, 0, "seq:0=c1;;2=c2").ok
    assert engine.state.instances["c1"].current_faith == CARDS["Sif"].faith + 2
    assert engine.get_effective_strength("c1") == friendly_strength + 2
    assert engine.state.instances["c2"].current_faith == 8
    assert engine.get_effective_strength("c2") == max(0, enemy_strength - 2)


def test_sequoia_doubles_total_strength_without_recounting_existing_buffs() -> None:
    engine = game("Sequoia")
    engine.state.players[0].attack[0] = "c0"
    inst = engine.state.instances["c0"]
    inst.blessed.append("buff_str:3")
    runtime_cards.on_enter_bind_triggers(engine, 0, "c0")
    before = engine.get_effective_strength("c0")
    engine._emit_event("on_this_card_kills_in_battle", 0, card="c0")
    assert engine.get_effective_strength("c0") == before * 2
    engine._emit_event("on_this_card_kills_in_battle", 0, card="c0")
    assert engine.get_effective_strength("c0") == before * 4
    assert inst.definition.strength == CARDS["Sequoia"].strength


def test_vasi_canopi_removes_passive_bonuses_as_well_as_activated_effects() -> None:
    engine = game("Vasi Canopi", "Odino", "Gungnir")
    p = engine.state.players[0]
    p.hand, p.attack[0], p.artifacts[0] = ["c0"], "c1", "c2"
    assert engine.get_effective_strength("c1") == CARDS["Odino"].strength + 4
    assert engine.play_card(0, 0, "c1").ok
    engine.destroy_saint_by_uid(0, "c1", cause="battle")
    assert "c1" in p.attack + p.defense
    assert engine.get_effective_strength("c1") == CARDS["Odino"].strength
    engine = GameEngine(GameState.from_dict(engine.state.to_dict()))
    assert engine.get_effective_strength("c1") == CARDS["Odino"].strength


def test_card_owned_damage_rule_halves_direct_attack_and_death_sin() -> None:
    engine = game("Sif", "Giorno 2: Cielo Terrestre", "Muninn")
    attacker, defender = engine.state.players
    attacker.attack[0], defender.artifacts[0], defender.attack[0] = "c0", "c1", "c2"
    engine.state.instances["c1"].owner = engine.state.instances["c2"].owner = 1
    engine.destroy_saint_by_uid(1, "c2", cause="battle")
    assert defender.sin == CARDS["Muninn"].faith // 2
    before = defender.sin
    strength = engine.get_effective_strength("c0")
    assert engine.attack(0, 0, None).ok
    assert defender.sin == before + strength // 2


def test_card_owned_bandage_rule_restores_faith_and_consumes_equipment() -> None:
    engine = game("Bende Consacrate", "Sif")
    player = engine.state.players[0]
    player.hand, player.attack[0] = ["c0"], "c1"
    assert engine.play_card(0, 0, "c1").ok
    engine.state.instances["c1"].current_faith = 0
    engine._cleanup_zero_faith_saints()
    assert player.attack[0] == "c1"
    assert engine.state.instances["c1"].current_faith == 1
    assert "c0" in player.graveyard
    engine.destroy_saint_by_uid(0, "c1", cause="battle")
    assert "c1" in player.graveyard


def test_player_counter_rules_apply_guardian_bonus_and_altar_protection() -> None:
    engine = game("Altare dei Sette Sigilli", "Custode dei Sigilli", "Cura")
    player = engine.state.players[0]
    player.building, player.attack[0] = "c0", "c1"
    engine.state.instances["c2"].owner = 1
    base_faith = engine.state.instances["c1"].current_faith
    base_strength = engine.get_effective_strength("c1")
    runtime_cards._apply_effect(engine, 0, "c0", [], EffectSpec(
        action="add_player_counter", flag="sigilli", amount=6,
    ))
    assert runtime_cards.get_player_counter(engine, 0, "sigilli") == 6
    assert engine.state.instances["c1"].current_faith == base_faith + 8
    assert engine.get_effective_strength("c1") == base_strength + 8
    engine.state.flags["_runtime_effect_source"] = "c2"
    engine.destroy_any_card(0, "c0")
    assert player.building == "c0"
    assert runtime_cards.get_player_counter(engine, 0, "sigilli") == 6 - int(CARDS["Cura"].crosses)


def test_kah_ok_script_resolves_its_threshold_and_sin_cost() -> None:
    engine = game("Kah-ok")
    player = engine.state.players[0]
    player.attack[0] = "c0"
    engine.state.instances["c0"].current_faith = 8
    runtime_cards.on_enter_bind_triggers(engine, 0, "c0")
    engine._emit_event("on_my_turn_start", 0)
    assert "c0" in player.graveyard
    assert player.sin == CARDS["Kah-ok"].faith + 10


def test_custom_actions_are_dispatched_only_from_the_owning_script(monkeypatch) -> None:
    engine = game("Sif", "Muninn")
    calls = []

    def custom_action(runtime, engine, owner_idx, source_uid, targets, effect):
        calls.append((owner_idx, source_uid, targets))
        engine.state.instances[source_uid].current_faith += 3

    script = replace(runtime_cards.get_script("Sif"),
        action_handlers={"test_custom_action": custom_action},
        on_play_mode="scripted",
        on_play_actions=[ActionSpec(TargetSpec(type="source_card"), EffectSpec(action="test_custom_action"))],
    )
    monkeypatch.setitem(runtime_cards._scripts, "sif", script)
    before = engine.state.instances["c0"].current_faith
    runtime_cards.resolve_play(engine, 0, "c0", None)
    runtime_cards._apply_effect(engine, 0, "c1", [], EffectSpec(action="test_custom_action"))
    assert calls == [(0, "c0", ["c0"])]
    assert engine.state.instances["c0"].current_faith == before + 3


def test_quick_target_defaults_follow_script_preferences() -> None:
    engine = game("Moribondo", "Cura", "Corruzione", "Sif", "Muninn")
    player, opponent = engine.state.players
    player.hand, player.attack[1], opponent.attack[2] = ["c0", "c1", "c2"], "c3", "c4"
    engine.state.instances["c4"].owner = 1
    session = WebGameSession.__new__(WebGameSession)
    session.engine = engine
    assert session._default_quick_target(0, 0) == "a2"
    assert session._default_quick_target(0, 1) == "a2"
    assert session._default_quick_target(0, 2) == "a3"


def test_card_script_restores_legacy_merged_zone_state() -> None:
    engine = game("Promessa dell'oltretomba")
    engine.state.flags["oltretomba_promise_active"] = {"0": True, "1": False}
    restored = GameEngine(GameState.from_dict(engine.state.to_dict()))
    assert restored.state.flags["deck_graveyard_merge_active"] == {"0": True, "1": False}
    assert "oltretomba_promise_active" not in restored.state.flags


@pytest.mark.parametrize("name", [name for name, card in CARDS.items() if not card.is_token])
def test_play_check_on_empty_field_preserves_hand(name: str) -> None:
    engine = game(name)
    player = engine.state.players[0]
    player.hand = ["c0"]
    allowed, _ = runtime_cards.can_play(engine, 0, "c0", target=None)
    assert isinstance(allowed, bool)
    assert player.hand == ["c0"]


@pytest.mark.parametrize("name, own, enemy", [
    ("Preghiera", 10, 15),
    ("Sacri Vasi", 1, 15),
    ("Corruzione", 15, 20),
    ("Yang Brucia Yin", 17, 17),
])
def test_sin_changes_for_both_players(name: str, own: int, enemy: int) -> None:
    engine = game(name)
    p, opponent = engine.state.players
    p.hand = ["c0"]
    p.sin = opponent.sin = 15
    assert engine.play_card(0, 0).ok
    assert (p.sin, opponent.sin) == (own, enemy)


@pytest.mark.parametrize("name, own, enemy", [
    ("Pioggia", 4, 0),
    ("Pioggia Acida", -2, -2),
    ("Tempesta", 0, -3),
    ("Tempesta di Sabbia", -3, -3),
])
def test_mass_faith_effects_cover_both_rows(name: str, own: int, enemy: int) -> None:
    engine = game(name, "Sif", "Muninn", "Sif", "Muninn")
    engine.state.players[0].hand = ["c0"]
    for index, player in enumerate(engine.state.players):
        player.attack[0] = f"c{2 * index + 1}"
        player.defense[0] = f"c{2 * index + 2}"
        for uid in (player.attack[0], player.defense[0]):
            engine.state.instances[uid].owner = index
            engine.state.instances[uid].current_faith = 10
    assert engine.play_card(0, 0).ok
    assert [engine.state.instances[f"c{i}"].current_faith for i in range(1, 5)] == [
        10 + own, 10 + own, 10 + enemy, 10 + enemy,
    ]


@pytest.mark.parametrize("target", [None, "c1", "c1,c1", "c1,c3", "c1,c4"])
def test_quick_healing_rejects_bad_selection_without_consuming_card(target):
    engine = game("Cura Rapida", "Sif", "Muninn", "Sif", "Muninn")
    player, enemy = engine.state.players
    player.hand = ["c0", "c4"]
    player.attack[:2] = ["c1", "c2"]
    enemy.attack[0] = "c3"
    engine.state.instances["c3"].owner = 1
    engine.state.active_player = 1
    before = [card.current_faith for card in engine.state.instances.values()]
    assert not engine.quick_play(0, 0, target).ok
    assert player.hand == ["c0", "c4"] and not player.graveyard
    assert [card.current_faith for card in engine.state.instances.values()] == before


def test_quick_healing_resolves_during_enemy_turn():
    engine = game("Cura Rapida", "Sif", "Muninn")
    player = engine.state.players[0]
    player.hand = ["c0"]
    player.attack[0], player.defense[0] = "c1", "c2"
    engine.state.active_player = 1
    assert engine.quick_play(0, 0, "c1,c2").ok
    assert player.graveyard == ["c0"]
    for uid in ("c1", "c2"):
        inst = engine.state.instances[uid]
        assert inst.current_faith == inst.definition.faith + 3


@pytest.mark.parametrize("sacrifices", ["", "c1,c1,c1", "c1,c2", "c1,c2,c3,c4", "c1,c2,c9"])
def test_portatore_requires_exactly_three_distinct_plagues(sacrifices):
    engine = game("Portatore delle Piaghe", *["Piaga Ignota"] * 4)
    player = engine.state.players[0]
    player.hand = ["c0", "c1", "c2"]
    player.graveyard = ["c3", "c4"]
    result = engine.play_card(0, 0, f"a1|sac:{sacrifices}")
    assert not result.ok
    assert player.hand == ["c0", "c1", "c2"]
    assert player.graveyard == ["c3", "c4"]
    assert not player.excommunicated and not any(player.attack)


def test_portatore_pays_from_both_zones_without_inspiration():
    engine = game("Portatore delle Piaghe", *["Piaga Ignota"] * 3)
    player = engine.state.players[0]
    player.hand, player.graveyard = ["c0", "c1"], ["c2", "c3"]
    player.inspiration = 0
    assert engine.play_card(0, 0, "a1|sac:c1,c2,c3").ok
    assert player.attack[0] == "c0"
    assert not player.hand and not player.graveyard
    assert sorted(player.excommunicated) == ["c1", "c2", "c3"]


def test_rejected_sacrifice_preserves_temporary_and_regular_inspiration():
    engine = game("Brigante", "Sif")
    player = engine.state.players[0]
    player.hand, player.attack[0] = ["c0"], "c1"
    player.inspiration, player.temporary_inspiration = 10, 1
    engine.state.flags["drawn_play_cost_override_until_turn_end"] = {"0": {"c0": 3}}
    assert not engine.play_card(0, 0, "a2|sac:missing").ok
    assert (player.inspiration, player.temporary_inspiration) == (10, 1)
    assert player.hand == ["c0"] and player.attack[0] == "c1"


def test_invalid_preparation_drop_keeps_innate():
    innate = next(name for name, card in CARDS.items() if card.card_type == "Innata")
    engine = game(innate, "Sif", "Muninn")
    engine.state.phase = "preparation"
    player = engine.state.players[0]
    player.hand, player.attack[0] = ["c0", "c1"], "c2"
    assert not engine.play_card(0, 1, "a1").ok
    assert player.hand == ["c0", "c1"]


@pytest.mark.parametrize("name", [name for name, card in CARDS.items() if not card.is_token])
def test_actual_play_with_populated_field_and_zone_integrity(name):
    """Run the actual dispatcher for every collectible, including refused plays."""
    engine = game(name, "Sif", "Muninn", "Sif", "Muninn", "Acqua", "Sif", "Muninn",
                  "Preghiera", "Cura", "Sif", "Muninn", "Sif", "Muninn")
    engine.rng.seed(7)
    state = engine.state
    p, enemy = state.players
    p.hand, p.deck = ["c0", "c8"], ["c6", "c7", "c9"]
    p.attack[0], p.defense[0] = "c1", "c2"
    enemy.attack[0], enemy.defense[0], enemy.artifacts[0] = "c3", "c4", "c5"
    enemy.hand, enemy.deck = ["c10"], ["c11", "c12", "c13"]
    for uid in ("c3", "c4", "c5", "c10", "c11", "c12", "c13"):
        state.instances[uid].owner = 1
    p.sin = enemy.sin = 25
    p.inspiration = 20
    kind = CARDS[name].card_type
    if kind == "Innata":
        state.phase = "preparation"
    target = {"Santo": "a2", "Benedizione": "c1", "Maledizione": "c3"}.get(kind)
    result = engine.play_card(0, 0, target)
    if not result.ok:
        assert p.hand == ["c0", "c8"]
        assert p.inspiration == 20
    occupied = []
    for side in state.players:
        for zone in (side.hand, side.deck, side.attack, side.defense, side.artifacts, [side.building],
                     side.graveyard, side.excommunicated, side.white_deck):
            occupied.extend(uid for uid in zone if uid)
        assert side.inspiration >= 0
    assert len(occupied) == len(set(occupied)), name
    assert set(occupied) <= state.instances.keys()


@pytest.mark.parametrize("discard_count", range(4))
def test_monsone_discards_three_distinct_cards_and_removes_them_from_source(discard_count):
    engine = game("Monsone", *(["Sif"] * 7))
    p = engine.state.players[0]
    p.hand = ["c0", "c1", "c2", "c3"]
    p.deck = ["c4", "c5", "c6", "c7"]
    selected = p.hand[1:1 + discard_count]
    expected = selected + list(reversed(p.deck))[:3 - discard_count]
    assert engine.play_card(0, 0, "monsone:discard=" + ",".join(selected) + ";return=").ok
    assert set(p.graveyard) == set(expected + ["c0"])
    assert not set(p.graveyard).intersection(p.hand + p.deck)
    assert len(p.deck) + len(p.hand) == 4


def test_blocked_artifact_keeps_card_and_inspiration(monkeypatch):
    from holywar.core import query_helpers

    engine = game("Acqua")
    player = engine.state.players[0]
    player.hand = ["c0"]
    player.inspiration = 10
    monkeypatch.setattr(query_helpers, "get_blocked_artifact_slots_for_player", lambda *_: set(range(4)))
    assert not engine.play_card(0, 0).ok
    assert player.hand == ["c0"] and player.inspiration == 10


def test_ai_chain_uses_two_legal_targets_for_quick_healing():
    engine = game("Cura Rapida", "Sif", "Muninn")
    ai = engine.state.players[1]
    ai.hand, ai.attack[0], ai.defense[0] = ["c0"], "c1", "c2"
    for card in engine.state.instances.values():
        card.owner = 1
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.engine = engine
    session._start_chain(0)
    assert session.chain_priority_idx == 1
    assert session._perform_ai_chain_step().ok
    assert ai.graveyard == ["c0"] and not session.chain_active
    for uid in ("c1", "c2"):
        inst = engine.state.instances[uid]
        assert inst.current_faith == inst.definition.faith + 3


@pytest.mark.parametrize("index", range(4))
def test_choose_which_artifact_to_replace_on_full_board(index):
    session = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
    session.engine = game("Acqua", "Aria", "Terra", "Fuoco", "Campana", "Sif")
    player, enemy = session.engine.state.players
    enemy.deck = ["c5"]
    player.artifacts = ["c1", "c2", "c3", "c4"]
    player.hand = ["c0"]
    player.inspiration = 10
    expected = player.artifacts.copy()
    removed = expected[index]
    expected[index] = "c0"
    assert session._card("c0", hand_owner=0)["placements"] == ["r1", "r2", "r3", "r4"]
    result = session.action({"type": "play", "uid": "c0", "target": f"r{index + 1}"})
    assert result["ok"], result["message"]
    assert player.artifacts == expected
    assert player.graveyard == [removed]
    assert not player.hand and player.inspiration == 10 - CARDS["Acqua"].faith


def test_artifact_replacement_respects_blocked_slots_and_does_not_spend_on_invalid_choice(monkeypatch):
    from holywar.core import card_play, query_helpers

    engine = game("Acqua", "Aria", "Terra", "Fuoco", "Campana")
    player = engine.state.players[0]
    player.artifacts = ["c1", "c2", "c3", "c4"]
    player.hand = ["c0"]
    player.inspiration = 10
    monkeypatch.setattr(query_helpers, "get_blocked_artifact_slots_for_player", lambda *_: {1})
    assert card_play.artifact_play_slots(engine, 0) == [0, 2, 3]
    for target in (None, "r2", "a1", "r5"):
        assert not engine.play_card(0, 0, target).ok
        assert player.hand == ["c0"] and player.inspiration == 10
        assert player.artifacts == ["c1", "c2", "c3", "c4"] and not player.graveyard
    player.artifacts[2] = None
    assert card_play.artifact_play_slots(engine, 0) == [2]
    assert not engine.play_card(0, 0, "r1").ok
    assert engine.play_card(0, 0).ok
    assert player.artifacts == ["c1", "c2", "c0", "c4"] and not player.graveyard


@pytest.mark.parametrize("target", [None, 0])
@pytest.mark.parametrize("copies, damage", [(0, 2), (1, 4), (2, 8), (3, 16), (4, 32)])
def test_fiamma_burns_once_per_attack_and_each_friendly_incendio_doubles(target, copies, damage):
    engine = game("Seguace", "Fiamma Primordiale", "Albero di Pietra", "Otto tini di Izumo",
                  "Recinto degli otto varchi", "Incendio", *(["Incendio"] * copies))
    state = engine.state
    attacker, defender = state.players
    attacker.attack[0] = "c0"
    attacker.building = "c4"
    attacker.artifacts[:2] = ["c3", "c5"]
    defender.building = "c1"
    if target is not None:
        defender.attack[0] = "c2"
    for i in range(copies):
        defender.artifacts[i] = f"c{i+6}"
    for uid in ["c1", "c2", *filter(None, defender.artifacts)]:
        state.instances[uid].owner = 1
    state.instances["c0"].current_faith = 40
    assert engine.attack(0, 0, target).ok
    assert state.instances["c0"].current_faith == 40 - damage
    assert not engine.attack(0, 0, target).ok
    assert state.instances["c0"].current_faith == 40 - damage


@pytest.mark.parametrize("target", [None, 0])
@pytest.mark.parametrize("shield", [True, False])
def test_fiamma_precedes_the_hit_and_heals_only_on_kill(target, shield):
    engine = game("Seguace", "Fiamma Primordiale", "Albero di Pietra")
    state = engine.state
    attacker, defender = state.players
    attacker.attack[0] = "c0"
    defender.building = "c1"
    defender.sin = 10
    state.instances["c1"].owner = state.instances["c2"].owner = 1
    if target is not None:
        defender.attack[0] = "c2"
    if shield:
        state.flags["attack_shield_turn"] = {"1": state.turn_number}
    state.instances["c0"].current_faith = 3 if shield else 2
    before = state.instances["c2"].current_faith
    assert engine.attack(0, 0, target).ok
    assert state.instances["c2"].current_faith == before
    if shield:
        assert state.instances["c0"].current_faith == 1 and defender.sin == 10
    else:
        assert "c0" in attacker.graveyard and defender.sin == 8


@pytest.mark.parametrize("token", [name for name, card in CARDS.items() if card.is_token])
@pytest.mark.parametrize("route", ["board", "move_to_hand", "return_to_hand"])
def test_token_return_destroys_even_with_full_hand(token, route):
    engine = game(token, "Filo di Arianna", "Sif", *(["Cura"] * 8))
    player = engine.state.players[0]
    player.attack[0], player.defense[0] = "c0", "c2"
    player.artifacts[0] = "c1"
    player.hand = [f"c{i}" for i in range(3, 11)]
    hand = player.hand.copy()
    if route == "board":
        engine.move_board_card_to_hand(0, "c0")
    else:
        runtime_cards._apply_effect(engine, 0, "c1", ["c0"], EffectSpec(action=route))
    assert player.hand == hand
    assert player.attack[0] == "c2" and player.defense[0] is None
    assert not player.graveyard and not player.white_deck and not player.sin
    history = engine.state.flags["rule_history"]
    events = [entry[0] for entry in history if entry[2] == "c0"]
    assert events.count("on_card_destroyed_on_field") == 1
    assert events.count("on_saint_destroyed_by_effect") == 1
    assert "on_saint_defeated_in_battle" not in events and "on_to_hand" not in events


def test_token_return_triggers_micelio_and_promotes_defense():
    engine = game("Filo di Arianna", "Token Albero", "Micelio del sottobosco", "Cura", "Sif")
    player, enemy = engine.state.players
    player.artifacts[0] = "c0"
    player.attack[0], player.defense[0] = "c1", "c2"
    player.deck, enemy.deck = ["c3"], ["c4"]
    assert engine.activate_ability(0, "r1").ok
    assert player.hand == ["c3"] and player.attack[0] == "c2"
    assert engine.state.instances["c2"].current_faith == CARDS["Micelio del sottobosco"].faith - 1


def test_multiple_returns_only_count_non_tokens_reaching_hand():
    from holywar.effects.card_scripts.operations import Effect

    engine = game("Filo di Arianna", "Token Albero", "Sif")
    player = engine.state.players[0]
    player.artifacts[0] = "c0"
    player.attack[:2] = ["c1", "c2"]
    returned = Effect(engine, 0, "c0").move_many(["c1", "c2"], "h")
    assert returned == player.hand == ["c2"]
    assert not any(player.attack) and not player.graveyard
