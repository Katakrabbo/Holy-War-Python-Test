from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Giuramento dei cinque fratelli"


def when_require(c, value):
    return (
        c.distinct("sg", "Pandava") == 5
        and bool(c.summon_candidates("g", "Pandava"))
        and any(c.pickable(u) for u in c.pool("F"))
    )


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.distinct("sg", "Pandava") == 5:
        slots = c.p.attack.count(None) + c.p.defense.count(None)
        c.summon_many(c.many(c.summon_candidates("g", "Pandava"), min(2, slots), upto=True))
        c.move_many(c.many("F", c.distinct("s", "Pandava")), "x")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_giuramento_dei_cinque_fratelli_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_giuramento_dei_cinque_fratelli_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
