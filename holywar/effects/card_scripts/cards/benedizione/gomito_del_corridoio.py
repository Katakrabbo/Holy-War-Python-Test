from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Gomito del corridoio"


def when_reaction_attack(c, value):
    if c.target() and c.pool("d"):
        c.react(c.target())


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.reaction():
        c.buff(c.swap(c.reaction(), c.pick("d")), 4)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "attack",
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_gomito_del_corridoio_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_gomito_del_corridoio_play": on_play}


RULE_HOOKS = {"listen:reaction_attack": when_reaction_attack}
