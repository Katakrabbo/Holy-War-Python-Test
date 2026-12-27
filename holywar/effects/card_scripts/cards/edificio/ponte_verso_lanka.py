from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ponte verso Lanka"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.advance("Vanara")


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if c.mine and c.origin == "defense" and c.iscard(x, "Vanara"):
        c.add(u, "Ponte")
        if c.counters(u, "Ponte") >= 2 and c.has("Rama", "hg") and c.ask() and c.spend("Ponte", 2, [u]):
            c.call("Rama")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ponte_verso_lanka_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ponte_verso_lanka_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Vanara", "d") and c.pool("a"))


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_position_changed": when_on_position_changed}
