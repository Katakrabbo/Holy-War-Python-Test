from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kagura dell’alba"


def when_require(c, value):
    return c.once_available(shared=True) and bool(c.summon_candidates("hg", ["Ame no Uzume", "Ame no Tajikarao"]))


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.call(["Ame no Uzume", "Ame no Tajikarao"])
    c.take(c.pick("g", lambda v: c.iscard(v, "Kagura") and c.name(v) != "Kagura dell’alba", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kagura_dellalba_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_kagura_dellalba_play": on_play}
RULE_HOOKS = {"listen:require": when_require}
