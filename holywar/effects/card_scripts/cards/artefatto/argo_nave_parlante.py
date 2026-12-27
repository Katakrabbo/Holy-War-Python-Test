from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Argo, nave parlante"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("a")
    b = c.pick("d")
    if c.swap(a, b) and c.iscard(a, "Argonauta") and c.iscard(b, "Argonauta"):
        c.search("Argonauta")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_argo_nave_parlante_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_argo_nave_parlante_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("a") and c.pool("d"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
