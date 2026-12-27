from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Eclissi sulla pianura celeste"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Grotta celeste"):
        c.buff(c.pool("S"), -4, -4)
    else:
        c.buff(c.pick("S"), -4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_eclissi_sulla_pianura_celeste_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_eclissi_sulla_pianura_celeste_play": on_play}
