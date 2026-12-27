from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tiro nell’anello"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.together("Palla di caucciù", "Hunahpu", "Ixbalanque"):
        c.destroy(c.pick("R"))
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tiro_nellanello_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tiro_nellanello_play": on_play}
