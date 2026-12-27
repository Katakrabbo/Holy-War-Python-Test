from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ninshubur"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Inanna", "g") and c.ask():
        c.call("Enki", "l")
    else:
        c.search("Inanna")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ninshubur_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ninshubur_enter": on_enter}
