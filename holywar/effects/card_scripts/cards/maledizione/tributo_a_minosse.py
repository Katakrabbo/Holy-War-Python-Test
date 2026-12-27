from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tributo a Minosse"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.sin(3 * c.count("D"))
    if c.has("Minosse"):
        c.destroy(c.pick("D"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tributo_a_minosse_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tributo_a_minosse_play": on_play}
