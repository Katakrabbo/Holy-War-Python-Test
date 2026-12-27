from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vishnu"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Deva", "g")
    c.call("Asura", "g")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.spend("Nettare", 4):
        c.move_many(c.many("F", 2, upto=True), "x")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_vishnu_enter"}}],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vishnu_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_vishnu_enter": on_enter, "resolve_vishnu_activate": on_activate}


def can_activate(c, value):
    return bool(c.total("Nettare") >= 4 and c.pool("F"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
