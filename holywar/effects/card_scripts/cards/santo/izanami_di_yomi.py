from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Izanami di Yomi"


def when_on_card_excommunicated(c, value):
    x = c.x
    if c.mine and c.iscard(x, "M"):
        c.sin(4)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.take(c.pick("x", "M")):
        c.sin(3, False)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_izanami_di_yomi_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_izanami_di_yomi_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("M", "x"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
    "listen:on_card_excommunicated": when_on_card_excommunicated,
}
