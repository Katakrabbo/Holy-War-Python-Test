from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Scelta dei caduti"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.reveal(3, lambda a: c.iscard(a, "S") and c.iscard(a, ["*Einherjar", "*Valchiria"]))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_scelta_dei_caduti_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_scelta_dei_caduti_play": on_play}
