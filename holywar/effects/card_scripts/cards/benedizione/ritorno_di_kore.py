from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ritorno di Kore"


def when_require(c, value):
    return bool(c.summon_candidates("g", "Persefone"))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.call("Persefone", "g"):
        return
    if c.has("Demetra"):
        for v in c.pool("s"):
            c.buff(v, 0, c.base(v), True)
    c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ritorno_di_kore_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ritorno_di_kore_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
