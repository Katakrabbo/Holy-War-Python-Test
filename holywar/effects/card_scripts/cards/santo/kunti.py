from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kunti"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(
        "Pandava", "g", "f" if c.distinct("s", "Pandava") >= 2 and c.ask("Evocare il Pandava?") else "h"
    )


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kunti_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_kunti_activate": on_activate}
