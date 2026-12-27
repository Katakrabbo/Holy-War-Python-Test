from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Spada nella coda"


def when_require(c, value):
    return (
        (c.has("Yamata no Orochi") or c.count("g", "Giara di sake") >= 2)
        and bool(c.summon_candidates("hg", "Susanoo"))
    )


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Yamata no Orochi") or c.count("g", "Giara di sake") >= 2:
        c.call("Susanoo")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_spada_nella_coda_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_spada_nella_coda_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
