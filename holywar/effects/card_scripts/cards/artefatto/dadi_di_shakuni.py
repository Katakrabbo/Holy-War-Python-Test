from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dadi di Shakuni"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.discard()
    if a and c.p.deck:
        b = c.p.deck[-1]
        if c.kind(a) == c.kind(b):
            c.take(b)
            c.draw(2)
        else:
            c.send(b)
            c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dadi_di_shakuni_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_dadi_di_shakuni_activate": on_activate}


def can_activate(c, value):
    return bool(c.p.hand and c.p.deck)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
