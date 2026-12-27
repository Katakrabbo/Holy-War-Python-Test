from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa delle lame"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("Ss"), 0, -5 if c.has("Casa dei giaguari", "g") else -3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_delle_lame_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_delle_lame_play": on_play}
