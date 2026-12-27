from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Cerusico"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    a = c.pick("s", lambda v: v != u)
    if a:
        c.buff(u, -2)
        c.buff(a, 5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_cerusico_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_cerusico_activate": on_activate}


def can_activate(c, value):
    return bool(c.count("s") > 1)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
