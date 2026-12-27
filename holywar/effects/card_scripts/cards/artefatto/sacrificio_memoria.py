from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sacrificio: Memoria"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("h", lambda v: c.has(c.name(v), "g"))
    if a:
        c.ban(a)
        c.ban(c.pick("g", c.name(a)))
        c.take(c.pick("x", lambda v: c.name(v) != c.name(a)))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sacrificio_memoria_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_sacrificio_memoria_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("h", lambda v: c.has(c.name(v), "g")))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
