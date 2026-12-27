from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ashinazuchi"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Tenazuchi")
    if c.has("Giara di sake") and c.ask():
        c.call("Tenazuchi", "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ashinazuchi_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ashinazuchi_enter": on_enter}
