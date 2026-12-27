from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dhanvantari"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.call("Vaso di amrita", "l")
    if a and c.ask():
        c.collect("Nettare", a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dhanvantari_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_dhanvantari_enter": on_enter}
