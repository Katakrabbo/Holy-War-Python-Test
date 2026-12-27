from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Abbattimento dei cedri"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if any((c.back(v) for v in c.pool("a"))):
        c.destroy_all(c.many("R", 2, upto=True))
        if c.has("Ascia dei cedri"):
            c.destroy(c.pick("B", optional=True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_abbattimento_dei_cedri_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_abbattimento_dei_cedri_play": on_play}
