from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Piena dell’Eufrate"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.spend("Acqua", 4):
        c.sin(4 * len(c.move_many(c.pool("A"), "h")))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_piena_delleufrate_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_piena_delleufrate_play": on_play}
