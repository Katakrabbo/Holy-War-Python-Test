from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sogno della scure"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Ninsun", "Gilgamesh"] if c.has("Enkidu") else "Ninsun")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sogno_della_scure_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sogno_della_scure_play": on_play}
