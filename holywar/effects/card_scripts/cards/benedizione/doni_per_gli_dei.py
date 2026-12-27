from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Doni per gli dèi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.pick("h", ["Thor", "Odino"]):
        c.reveal(5, "A")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_doni_per_gli_dei_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_doni_per_gli_dei_play": on_play}
