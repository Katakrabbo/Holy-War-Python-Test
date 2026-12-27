from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ultime riserve"


def candidates(c):
    return c.summon_candidates("h", lambda v: c.iscard(v, "S") and c.rarity(v) <= 6)


def when_require(c, value):
    return not c.pool("s") and c.count("S") >= 2 and bool(candidates(c))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.pool("s") and c.count("S") >= 2:
        c.summon_many(c.many(candidates(c), 2, distinct=True, upto=True))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ultime_riserve_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ultime_riserve_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
