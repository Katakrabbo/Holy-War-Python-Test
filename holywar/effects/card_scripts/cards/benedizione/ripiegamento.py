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
    "chain_mode": "reaction",
    "chain_event": "target",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ripiegamento_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ripiegamento_play": on_play}


RULE_HOOKS = {"listen:reaction_target": when_reaction_target}
