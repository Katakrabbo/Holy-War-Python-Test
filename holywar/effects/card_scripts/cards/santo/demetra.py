from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Demetra"


def when_on_enter_field(c, value):
    x = c.x
    if c.mine and c.name(x) == "Persefone":
        c.buff(c.pool("s"), 5, 5)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Persefone", "g") and c.send(c.pick("r")):
        c.call("Persefone", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_demetra_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_demetra_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Persefone", "g") and c.pool("r"))


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_enter_field": when_on_enter_field}
