from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Pietra all’ingresso di Yomi"


def when_reaction_summon(c, value):
    x = c.x
    if c.origin == "graveyard":
        c.react(x)


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.reaction():
        c.cancel()
        c.move_many(c.many("G", 2, "S", upto=True), "x")


SCRIPT = {
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_pietra_allingresso_di_yomi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_pietra_allingresso_di_yomi_play": on_play}


def when_require(c, value):
    return bool(c.reaction())


RULE_HOOKS = {"listen:require": when_require, "listen:reaction_summon": when_reaction_summon}
