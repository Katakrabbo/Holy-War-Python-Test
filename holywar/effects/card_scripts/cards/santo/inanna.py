from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Inanna"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.send(c.pick("hr", "A")):
        c.move_many(c.many("l", 2, "Porta del Kur", True, True), "h")
        c.shuffle()


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    c.draw(c.distinct("g", "Porta del Kur") // 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_inanna_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_inanna_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("A", "hr"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
