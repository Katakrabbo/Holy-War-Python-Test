from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Grotta celeste"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.distinct("g", "Kagura") >= 3 and c.has("Amaterasu", "hlg") and (c.count("s") < 6):
        c.move_many(c.many("g", 3, "Kagura", True), "x")
        c.send(u)
        c.call("Amaterasu", "hlg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_grotta_celeste_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_grotta_celeste_activate": on_activate}


def can_activate(c, value):
    return bool(c.distinct("g", "Kagura") >= 3 and c.has("Amaterasu", "hlg") and c.count("s") < 6)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
