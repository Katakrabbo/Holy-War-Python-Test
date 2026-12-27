from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fermentazione del riso"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.move_many(c.many("l", 2, "Giara di sake", upto=True), "h")
    c.shuffle()
    if c.has("Mastro del sake"):
        c.inspire(4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fermentazione_del_riso_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_fermentazione_del_riso_play": on_play}
