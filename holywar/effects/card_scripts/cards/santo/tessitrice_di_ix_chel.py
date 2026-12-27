from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tessitrice di Ix Chel"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.bottom(c.pick("h", "*Chicco")):
        c.shuffle()
        c.draw()
        c.heal(3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tessitrice_di_ix_chel_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_tessitrice_di_ix_chel_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("*Chicco", "h"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
