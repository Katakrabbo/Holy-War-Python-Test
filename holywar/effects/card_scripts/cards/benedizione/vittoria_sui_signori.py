from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vittoria sui Signori"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Hunahpu") and c.has("Ixbalanque") and c.equipped("Palla di caucciù"):
        c.take(c.pick("F"))
        c.heal(6)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vittoria_sui_signori_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_vittoria_sui_signori_play": on_play}
