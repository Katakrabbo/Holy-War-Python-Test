from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Misogi dei tre luminari"


def candidates(c):
    return c.summon_candidates("lg", ["Grotta celeste", "Tsukuyomi", "Susanoo"])


def when_require(c, value):
    return c.has("Izanagi") and bool(candidates(c))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Izanagi"):
        c.summon_many(c.many(candidates(c), 2, distinct=True, upto=True))
        c.shuffle()
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_misogi_dei_tre_luminari_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_misogi_dei_tre_luminari_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
