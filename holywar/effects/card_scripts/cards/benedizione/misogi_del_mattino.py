from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Misogi del mattino"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Santuario sul torrente", "Sacerdote del grande harae"])
    c.heal(3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_misogi_del_mattino_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_misogi_del_mattino_play": on_play}
