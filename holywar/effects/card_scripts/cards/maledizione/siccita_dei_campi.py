from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Siccità dei campi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.send(c.pick("r", lambda v: c.counters(v, "Acqua") >= 2)):
        c.destroy_all(c.pool("BR"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_siccita_dei_campi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_siccita_dei_campi_play": on_play}
