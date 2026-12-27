from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Persefone"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("S"), -5)


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    if c.has("Seme di melagrana", "g") and c.ask() and c.once(shared=True):
        c.call("Seme di melagrana", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_persefone_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_persefone_enter": on_enter}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
