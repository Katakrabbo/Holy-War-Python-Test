from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Otto teste assopite"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = len(c.move_many(c.many("hr", 3, "Giara di sake", upto=True), "g"))
    c.buff(c.pool("S"), 0, -3 * n)
    if n >= 2:
        c.call("Yamata no Orochi", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_otto_teste_assopite_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_otto_teste_assopite_play": on_play}
