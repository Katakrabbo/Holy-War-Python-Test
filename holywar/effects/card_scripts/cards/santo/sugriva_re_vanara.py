from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sugriva, re Vanara"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.summon_many(
        c.many("lg", 2, lambda v: c.iscard(v, "Vanara") and c.rarity(v) <= 4, True, True), "defense"
    )
    c.shuffle()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sugriva_re_vanara_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_sugriva_re_vanara_enter": on_enter}
