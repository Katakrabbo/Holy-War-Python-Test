from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Amaterasu"


def when_require(c, value):
    return False


def when_summon_block(c, value):
    u = c.u
    x = c.x
    if x == u and c.name(c.data.get("source")) != "Grotta celeste":
        return True


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("s"), 5, 5)


def when_activation_block(c, value):
    x = c.x
    if not c.mine and c.iscard(x, "M") and c.has("Yata no Kagami"):
        return "Maledizioni bloccate."


def when_on_card_destroyed_on_field(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.take(c.pick("g", "Grotta celeste", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_amaterasu_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_amaterasu_enter": on_enter}
RULE_HOOKS = {
    "listen:require": when_require,
    "listen:summon_block": when_summon_block,
    "listen:activation_block": when_activation_block,
    "listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field,
}
