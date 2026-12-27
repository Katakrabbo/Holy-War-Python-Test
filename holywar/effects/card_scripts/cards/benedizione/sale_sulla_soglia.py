from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sale sulla soglia"


def when_reaction_curse(c, value):
    x = c.x
    c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.reaction():
        c.cancel()
        c.ban(c.reaction())
        c.heal(4)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "curse",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sale_sulla_soglia_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sale_sulla_soglia_play": on_play}


RULE_HOOKS = {"listen:reaction_curse": when_reaction_curse}
