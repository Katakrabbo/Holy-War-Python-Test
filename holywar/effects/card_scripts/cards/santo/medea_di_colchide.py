from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Medea di Colchide"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.take(c.pick("s", "Argonauta"))
    if a:
        c.call(lambda v: c.iscard(v, "Argonauta") and c.name(v) != c.name(a))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_medea_di_colchide_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_medea_di_colchide_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Argonauta", "s"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
