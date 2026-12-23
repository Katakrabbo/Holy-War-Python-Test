from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tregua armata"


def when_reaction_attack(c, value):
    x = c.x
    if not c.pool("s"):
        c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.reaction():
        c.cancel()
        c.turn.update({"no_direct:" + str(c.i): True})
        c.ban(u)


SCRIPT = {
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tregua_armata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tregua_armata_play": on_play}


def when_require(c, value):
    return bool(c.reaction())


RULE_HOOKS = {"listen:require": when_require, "listen:reaction_attack": when_reaction_attack}
