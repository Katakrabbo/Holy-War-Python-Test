from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Hel, sovrana dei morti"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("g", "S")
    b = c.pick("G", "S")
    if a and b:
        c.bottom(a)
        c.bottom(b)
        c.buff(c.pick("S"), -c.base(a) - c.base(b))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_hel_sovrana_dei_morti_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_hel_sovrana_dei_morti_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("S", "g") and c.has("S", "G"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
