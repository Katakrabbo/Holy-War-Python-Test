from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Cambio della guardia"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("a")
    b = c.pick("h", lambda v: c.iscard(v, "S") and c.base(v) < c.base(a))
    if a and b:
        c.replace_front(a, b)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_cambio_della_guardia_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_cambio_della_guardia_play": on_play}
