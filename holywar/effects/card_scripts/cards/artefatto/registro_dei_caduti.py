from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Registro dei caduti"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if c.mine and c.origin in FIELD and c.iscard(x, "S"):
        c.add(u, "Caduti")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.spend("Caduti", 2, [u]):
        c.call(lambda a: c.iscard(a, "S") and c.rarity(a) <= 5, "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_registro_dei_caduti_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_registro_dei_caduti_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Caduti") >= 2)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
