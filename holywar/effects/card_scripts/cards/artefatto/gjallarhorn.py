from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Gjallarhorn"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Heimdallr, guardiano del ponte") and c.send(u):
        c.search("Ragnarok")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_gjallarhorn_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_gjallarhorn_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Heimdallr, guardiano del ponte"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
