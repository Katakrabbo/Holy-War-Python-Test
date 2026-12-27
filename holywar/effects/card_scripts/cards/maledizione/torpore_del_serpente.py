from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Torpore del serpente"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.buff(c.pick("S"), 0, -3)
    if a and c.force(a) == 0 and (c.zone(a) in FIELD):
        c.ban(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_torpore_del_serpente_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_torpore_del_serpente_play": on_play}
