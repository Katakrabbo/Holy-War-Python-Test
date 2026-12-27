from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Erba Sanjivani"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("s"), 6)
    if c.has("Hanuman, eroe Vanara") and c.ask():
        c.call("Lakshmana", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_erba_sanjivani_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_erba_sanjivani_play": on_play}
