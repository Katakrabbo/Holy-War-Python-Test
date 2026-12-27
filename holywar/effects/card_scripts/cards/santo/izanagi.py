from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Izanagi"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = len(c.move_many(c.many("g", 3, "M", upto=True), "x"))
    c.heal(4 * n)
    c.draw(n)
    if n == 3 and c.ask():
        c.call("Izanami di Yomi")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_izanagi_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_izanagi_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("M", "g"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
