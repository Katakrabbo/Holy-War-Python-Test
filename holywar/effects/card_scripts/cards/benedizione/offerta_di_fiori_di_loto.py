from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Offerta di fiori di loto"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("s") >= 3:
        c.buff(c.pool("s"), 5)
        c.draw(2)
    else:
        c.buff(c.pick("s"), 5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_offerta_di_fiori_di_loto_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_offerta_di_fiori_di_loto_play": on_play}
