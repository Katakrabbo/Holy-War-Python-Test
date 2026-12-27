from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sacerdote del grande harae"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.discard("M"):
        c.draw(2)
        c.heal(5)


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
            "effect": {"action": "resolve_sacerdote_del_grande_harae_activate"},
        }
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_sacerdote_del_grande_harae_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("M", "h"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
