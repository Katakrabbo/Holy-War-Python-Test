from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dio del mais rinato"


def when_require(c, value):
    return c.distinct("g", "*Chicco") >= 4


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.move_many(c.many("g", 4, "*Chicco", True), "x")


def when_on_this_card_leaves_field(c, value):
    u = c.u
    x = c.x
    if x != u and c.mine and c.iscard(x, "S") and c.once():
        c.summon(c.pick("x", "*Chicco", True))


def when_cost(c, value):
    u = c.u
    x = c.x
    if x == u:
        return 0


def when_summon_block(c, value):
    u = c.u
    x = c.x
    if x == u:
        return True


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dio_del_mais_rinato_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_dio_del_mais_rinato_play": on_play}
RULE_HOOKS = {
    "listen:require": when_require,
    "listen:on_this_card_leaves_field": when_on_this_card_leaves_field,
    "listen:cost": when_cost,
    "listen:summon_block": when_summon_block,
}
