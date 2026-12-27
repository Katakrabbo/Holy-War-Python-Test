from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sentenza di Xibalba"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("g", "*Casa") >= 4:
        c.move_many(c.many("g", 4, "*Casa", True), "x")
        c.destroy_all(c.types("F", 2, True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sentenza_di_xibalba_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sentenza_di_xibalba_play": on_play}
