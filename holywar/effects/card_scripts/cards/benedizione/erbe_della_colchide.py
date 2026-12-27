from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Erbe della Colchide"


def when_require(c, value):
    return bool(c.summon_candidates("g", "Argonauta", "defense"))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.call("Argonauta", "g", "defense")
    if a and c.has("Medea di Colchide"):
        c.swap(c.pick("a"), a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_erbe_della_colchide_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_erbe_della_colchide_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
