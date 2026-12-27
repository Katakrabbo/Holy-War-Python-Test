from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Pianta della giovinezza"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.send(u):
        a = c.call("S", "g")
        if c.name(a) == "Enkidu":
            c.buff(c.pool("s"), 5)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_pianta_della_giovinezza_activate"},
        }
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_pianta_della_giovinezza_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("S", "g"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
