from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Shamash"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.reveal(3, ["B", "M"], 3, dest="g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_shamash_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_shamash_activate": on_activate}
