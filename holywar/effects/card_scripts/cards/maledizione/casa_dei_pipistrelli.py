from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa dei pipistrelli"


def when_reaction_attack(c, value):
    x = c.x
    c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.reaction(), 0, -4)
    if c.has("Camazotz"):
        c.cancel()


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "attack",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_dei_pipistrelli_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_dei_pipistrelli_play": on_play}


RULE_HOOKS = {"listen:reaction_attack": when_reaction_attack}
