from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mercato coperto"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("h")
    if a:
        c.bottom(a)
        c.search(lambda v: c.kind(v) == c.kind(a) and c.name(v) != c.name(a) and (c.rarity(v) <= 6))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mercato_coperto_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_mercato_coperto_activate": on_activate}


def can_activate(c, value):
    return bool(c.p.hand)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
