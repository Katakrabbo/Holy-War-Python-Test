from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "La legge del Kur"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.play(c.pick("g", ["B", "M"]), True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_la_legge_del_kur_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_la_legge_del_kur_activate": on_activate}


def can_activate(c, value):
    return bool(c.has(["B", "M"], "g"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
