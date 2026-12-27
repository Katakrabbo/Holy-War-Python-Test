from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Barcaiolo Urshanabi"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.ban(c.pick("g", "S", True)):
        c.search(["Pianta della giovinezza", "Viaggio oltre le acque della morte"])


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_barcaiolo_urshanabi_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_barcaiolo_urshanabi_enter": on_enter}
