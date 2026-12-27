from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Coda recisa"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("f", ["A", "Yamata no Orochi"])
    if c.destroy(a):
        c.destroy(c.pick("F"))
        if c.name(a) == "Yamata no Orochi":
            c.take(c.pick("g", "Susanoo", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_coda_recisa_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_coda_recisa_play": on_play}
