from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ruggito nella foresta"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("A")
    c.buff(a, -4) if c.back(a) else c.destroy(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ruggito_nella_foresta_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ruggito_nella_foresta_play": on_play}
