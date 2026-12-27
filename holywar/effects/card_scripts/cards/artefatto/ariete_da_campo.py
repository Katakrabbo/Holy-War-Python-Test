from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ariete da campo"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("Bb")
    n = c.faith(a)
    if a and c.discard() and c.destroy(a):
        c.sin(n, c.owner(a) == c.j)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ariete_da_campo_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ariete_da_campo_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("Bb") and c.p.hand)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
