from __future__ import annotations

CARD_NAME = "Li Tieguai"
SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "auto", "on_enter_mode": "auto", "play_targeting": "none",
}


def protect(runtime, engine, prevented, *, uid, **context):
    if prevented:
        return True
    target = engine.state.instances[uid]
    owner = engine._find_board_owner_of_uid(uid)
    if owner is None or "Ba Xian" not in target.definition.aliases:
        return False
    player = engine.state.players[owner]
    for key in player.attack + player.defense:
        if not key or engine.state.instances[key].effect_name != CARD_NAME:
            continue
        strength = engine.get_effective_strength(key)
        if strength <= 0 or (key == uid and strength == 1):
            continue
        from holywar.core.timing import responses_enabled
        if not responses_enabled(engine, owner, key):
            continue
        confirm = getattr(engine, "choose_protection", None)
        if callable(confirm) and not confirm(owner, key, uid):
            continue
        engine.state.instances[key].blessed.append("buff_str:-1")
        engine.note_change(key, "strength", -1, key)
        target.current_faith = max(1, target.current_faith or 0)
        engine.state.log(f"{CARD_NAME} perde 1 Forza e salva {target.definition.name}.")
        if engine.get_effective_strength(key) <= 0:
            with engine.credit_effect(owner, key):
                engine.destroy_saint_by_uid(owner, key, cause="effect", by_whom=key)
        return True
    return False


RULE_HOOKS = {"prevent_saint_destruction": protect}
