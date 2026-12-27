from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Inari"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.summon_many(c.many("lg", 2, "Volpe bianca di Inari", upto=True), "defense")
    c.shuffle()


def when_on_position_changed(c, value):
    x = c.x
    if c.mine and c.origin == "defense" and (c.name(x) == "Volpe bianca di Inari"):
        c.heal(4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_inari_enter"}}],
}
ACTION_HANDLERS = {"resolve_inari_enter": on_enter}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
