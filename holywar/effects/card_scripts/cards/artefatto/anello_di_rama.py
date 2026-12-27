from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Anello di Rama"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Sita") and c.has("Rama", "h") and c.ask("Evocare Rama?"):
        c.send(u)
        c.call("Rama", "h")
    elif c.has("Hanuman, eroe Vanara", "hl"):
        c.send(u)
        c.call("Hanuman, eroe Vanara", "hl", "defense")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_anello_di_rama_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_anello_di_rama_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Hanuman, eroe Vanara", "hl") or (c.has("Sita") and c.has("Rama", "h")))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
