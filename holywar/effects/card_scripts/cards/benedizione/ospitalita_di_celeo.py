from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ospitalità di Celeo"


def when_require(c, value):
    return c.once_available(shared=True) and c.has("*Eleusi", "s") and bool(c.summon_candidates("hg", "Demetra"))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("*Eleusi", "s") and c.once(shared=True):
        c.call("Demetra")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ospitalita_di_celeo_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ospitalita_di_celeo_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
