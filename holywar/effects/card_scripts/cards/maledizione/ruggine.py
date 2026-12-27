from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ruggine"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.destroy(c.pick("R", lambda a: c.faith(a) <= 2 * c.count("R")))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [{"target": {"type": "source_card"}, "effect": {"action": "resolve_ruggine_play"}}],
}
ACTION_HANDLERS = {"resolve_ruggine_play": on_play}
