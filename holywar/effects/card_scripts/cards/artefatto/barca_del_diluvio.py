from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Barca del diluvio"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.spend("Acqua", 3):
        a = c.ban(c.pick("Ss"))
        if a:
            c.sin(c.base(a), c.owner(a) == c.j)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_barca_del_diluvio_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_barca_del_diluvio_activate": on_activate}


def can_activate(c, value):
    return bool(c.total("Acqua") >= 3 and c.pool("Ss"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
