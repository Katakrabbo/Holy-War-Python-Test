from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vischio"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("S"), -4 if c.has(["Höðr", "Baldr"]) else -1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_vischio_play"}}],
}
ACTION_HANDLERS = {"resolve_vischio_play": on_play}
