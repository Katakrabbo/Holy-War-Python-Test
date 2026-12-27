from __future__ import annotations

CARD_NAME = """Albero Sacro"""

SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "noop",
    "on_activate_mode": "auto",
    "play_targeting": "none",
    "auto_play_on_draw": True,
    "end_turn_on_draw": True,
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [],
}


def summon_tree(c, value):
    if None in c.p.attack or None in c.p.defense:
        c.token("Token Albero")


def gain_faith(c, value):
    if c.data.get("controller", c.actor) == c.i and c.name(c.x) == "Token Albero":
        c.buff(c.u, faith=4 if c.has("Ruscello Sacro", "b") else 2)


def choose_auto_play_target(runtime, engine, target, *, player_idx, uid, preparation):
    if preparation or engine.state.instances[uid].effect_name != CARD_NAME:
        return target
    chooser = getattr(engine, "choose_auto_play_slot_from_draw", None)
    if not callable(chooser):
        return target
    player = engine.state.players[player_idx]
    slots = [f"a{i+1}" for i, card in enumerate(player.attack) if card is None]
    slots += [f"d{i+1}" for i, card in enumerate(player.defense) if card is None]
    if not slots:
        return target
    chosen = str(chooser(player_idx, uid, slots) or "").strip().lower()
    return chosen if chosen in slots else target


def auto_play_out_of_turn(runtime, engine, value, *, uid):
    return value or engine.state.instances[uid].effect_name == CARD_NAME


RULE_HOOKS = {
    "auto_play_out_of_turn": auto_play_out_of_turn,
    "auto_play_target": choose_auto_play_target,
    "listen:on_turn_end": summon_tree,
    "listen:on_saint_defeated_in_battle": gain_faith,
}


def ai_score(runtime, engine, score, *, uid, stage):
    if engine.state.instances[uid].effect_name != CARD_NAME:
        return score
    return score + {"permanent": 25, "building_play": 40, "building_tactical": 35}.get(stage, 0)


RULE_HOOKS["ai_score"] = ai_score
