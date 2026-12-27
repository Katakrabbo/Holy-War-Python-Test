from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mohini"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("S")
    b = c.pick("s", ["Deva", "Asura"])
    if a and b and c.spend("Nettare", 2):
        n = c.force(a)
        d = c.force(b) - n
        c.buff(b, 0, -d, True)
        c.buff(a, -n, d, True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mohini_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_mohini_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("S") and c.has(["Deva", "Asura"], "s") and c.total("Nettare") >= 2)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
