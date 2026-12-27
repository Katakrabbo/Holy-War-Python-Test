from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sillaba mancante"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.bottom(c.pick("x")):
        c.buff(c.pick("sS"), 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sillaba_mancante_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sillaba_mancante_play": on_play}
