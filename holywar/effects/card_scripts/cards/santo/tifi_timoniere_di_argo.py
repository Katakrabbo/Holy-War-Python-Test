from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tifi, timoniere di Argo"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("a", "Argonauta")
    b = c.pick("d", "Argonauta")
    if c.swap(a, b):
        c.buff([a, b], 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tifi_timoniere_di_argo_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_tifi_timoniere_di_argo_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Argonauta", "a") and c.has("Argonauta", "d"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
