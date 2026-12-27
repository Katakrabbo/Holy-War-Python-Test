from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Piuma di Ma'at"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    a = c.pick("h", "S")
    targets = [v for v in c.pool("S") if c.faith(v) == c.base(a)]
    if a and targets:
        c.destroy_all(targets)
        c.destroy(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_piuma_di_ma_at_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_piuma_di_ma_at_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("S", "h"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
