from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Filo di Arianna"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.take(c.pick("s", lambda v: not c.turn.get("thread:" + v)))
    if a:
        c.turn["thread:" + a] = True
    if c.name(a) == "Teseo":
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_filo_di_arianna_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_filo_di_arianna_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("s", lambda v: not c.turn.get("thread:" + v)))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
