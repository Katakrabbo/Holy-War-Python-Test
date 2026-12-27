from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Gullinbursti"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s")
    c.mem["target"] = a
    if c.name(a) == "Freyr, signore di Gullinbursti":
        c.buff(a, 4)


def when_strength(c, value):
    x = c.x
    if x == c.mem.get("target"):
        return value + 4


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_gullinbursti_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_gullinbursti_enter": on_enter}
RULE_HOOKS = {"listen:strength": when_strength}
