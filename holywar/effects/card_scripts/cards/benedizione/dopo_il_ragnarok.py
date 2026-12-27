from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dopo il Ragnarok"


def candidates(c):
    return c.summon_candidates("g", lambda a: c.iscard(a, "S") and c.rarity(a) <= 7)


def when_require(c, value):
    if not c.has("Ragnarok", "g") or c.pool("s"):
        return False
    return c.distinct(candidates(c)) >= 2


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Ragnarok", "g") and (not c.pool("s")):
        c.summon_many(c.many(candidates(c), 2, distinct=True), exhaust=True)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dopo_il_ragnarok_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_dopo_il_ragnarok_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
