from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Cesta del raccolto"


def when_on_enter_field(c, value):
    u = c.u
    x = c.x
    if c.mine and c.origin == "graveyard" and c.iscard(x, "S") and c.once():
        c.add(u, "Raccolto")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.spend("Raccolto", 2, [u]):
        c.take(c.pick("g", "B"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_cesta_del_raccolto_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_cesta_del_raccolto_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Raccolto") >= 2)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_enter_field": when_on_enter_field}
