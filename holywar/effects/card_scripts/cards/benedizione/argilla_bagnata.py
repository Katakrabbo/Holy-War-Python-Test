from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Argilla bagnata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("r")
    c.buff(a, 4)
    c.add(a, "Acqua", 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_argilla_bagnata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_argilla_bagnata_play": on_play}
