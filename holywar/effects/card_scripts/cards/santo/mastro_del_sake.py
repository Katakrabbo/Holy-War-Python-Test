from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mastro del sake"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Giara di sake", "l")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mastro_del_sake_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_mastro_del_sake_enter": on_enter}
