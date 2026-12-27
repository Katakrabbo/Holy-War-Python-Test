from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Signore delle sei prove"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.heal(2 * c.distinct("g", "*Casa"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_signore_delle_sei_prove_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_signore_delle_sei_prove_enter": on_enter}
