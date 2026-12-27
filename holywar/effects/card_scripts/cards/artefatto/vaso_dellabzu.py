from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vaso dell’Abzu"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    c.add(u, "Acqua", 3)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.spend("Acqua", 1, [u]):
        c.buff(c.pick("s"), 5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vaso_dellabzu_enter"}}
    ],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vaso_dellabzu_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_vaso_dellabzu_enter": on_enter, "resolve_vaso_dellabzu_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Acqua") >= 1)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
