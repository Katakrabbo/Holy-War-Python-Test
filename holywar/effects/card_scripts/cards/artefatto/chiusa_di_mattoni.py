from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Chiusa di mattoni"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.pool("RB") and c.spend("Acqua", 2):
        c.destroy(c.pick("RB"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_chiusa_di_mattoni_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_chiusa_di_mattoni_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("RB") and c.total("Acqua") >= 2)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
