from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Veleno Halahala"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.sin(8)
    c.sin(8, False)
    if c.has("Shiva, gola blu"):
        c.buff(c.pick("S"), -8)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_veleno_halahala_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_veleno_halahala_play": on_play}
