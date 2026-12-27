from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Scambio di prigionieri"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s")
    b = c.pick("S")
    n = c.faith(b) - c.faith(a)
    if a and b and c.take(a) and c.take(b) and (n > 0):
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_scambio_di_prigionieri_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_scambio_di_prigionieri_play": on_play}
