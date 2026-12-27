from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Conto in sospeso"


def when_reaction_destroy(c, value):
    x = c.x
    if c.iscard(x, "S"):
        c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.base(c.reaction())
    c.sin(n)
    c.heal(n)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "destroy",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_conto_in_sospeso_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_conto_in_sospeso_play": on_play}


RULE_HOOKS = {"listen:reaction_destroy": when_reaction_destroy}
