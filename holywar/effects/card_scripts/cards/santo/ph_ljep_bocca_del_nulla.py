from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ph'ljep, bocca del nulla"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("r")
    n = c.faith(a)
    if c.ban(a):
        c.ban(c.pick("F", lambda v: c.faith(v) <= n))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_ph_ljep_bocca_del_nulla_activate"},
        }
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ph_ljep_bocca_del_nulla_activate": on_activate}


def can_activate(c, value):
    return bool(c.pool("r"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
