from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Palla di caucciù"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.attach(c.pick("s"), 2, 2)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.host(u) and c.once(shared=True):
        c.take(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_palla_di_caucciu_play"}}
    ],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_palla_di_caucciu_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {
    "resolve_palla_di_caucciu_play": on_play,
    "resolve_palla_di_caucciu_activate": on_activate,
}


def can_activate(c, value):
    u = c.u
    return bool((str(c.i) + c.name(c.u) + ":") not in c.turn and (c.host(u)))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
