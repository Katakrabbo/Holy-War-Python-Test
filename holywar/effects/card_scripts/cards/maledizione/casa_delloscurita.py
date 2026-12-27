from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa dell’oscurità"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.mute(c.pick("Ss"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_delloscurita_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_delloscurita_play": on_play}
