from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Rimbalzo contro il muro"


def when_reaction_attack(c, value):
    x = c.x
    if c.target() and any((c.host(v) == c.target() for v in c.equipped("Palla di caucciù"))):
        c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.reaction(), -3)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "attack",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_rimbalzo_contro_il_muro_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_rimbalzo_contro_il_muro_play": on_play}


RULE_HOOKS = {"listen:reaction_attack": when_reaction_attack}
