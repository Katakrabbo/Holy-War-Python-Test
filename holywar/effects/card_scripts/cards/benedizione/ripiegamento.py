from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ripiegamento"


def when_reaction_target(c, value):
    x = c.x
    if c.iscard(x, "S") and c.data.get("curse"):
        c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.take(c.reaction()):
        c.draw()


SCRIPT = {
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ripiegamento_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ripiegamento_play": on_play}


def when_require(c, value):
    return bool(c.reaction())


RULE_HOOKS = {"listen:require": when_require, "listen:reaction_target": when_reaction_target}
