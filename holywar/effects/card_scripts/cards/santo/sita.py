from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sita"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Rama")


def when_on_position_changed(c, value):
    x = c.x
    if c.mine and c.origin == "defense" and c.iscard(x, "Vanara"):
        c.heal(4)
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_sita_enter"}}],
}
ACTION_HANDLERS = {"resolve_sita_enter": on_enter}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
