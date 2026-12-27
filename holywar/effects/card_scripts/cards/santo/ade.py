from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ade"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    a = c.send(c.pick("s", lambda v: v != u))
    if c.name(a) == "Persefone":
        c.sin(5 * c.destroy_all(c.many("F", 2, upto=True)))
    elif a:
        c.destroy(c.pick("F"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ade_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ade_activate": on_activate}


def can_activate(c, value):
    return bool(c.count("s") > 1 and c.pool("F"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
