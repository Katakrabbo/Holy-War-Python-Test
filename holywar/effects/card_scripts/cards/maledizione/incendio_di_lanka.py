from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Incendio di Lanka"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.advanced("Hanuman, eroe Vanara"):
        c.destroy_all(c.pool("RB"))
    else:
        c.destroy(c.pick("RB"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_incendio_di_lanka_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_incendio_di_lanka_play": on_play}
