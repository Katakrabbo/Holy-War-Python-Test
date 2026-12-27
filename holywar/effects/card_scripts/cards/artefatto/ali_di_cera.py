from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ali di cera"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.send(u) and (a := c.advance()):
        c.flags.setdefault("return_end", []).append(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ali_di_cera_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_ali_di_cera_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("a") and c.pool("d"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
