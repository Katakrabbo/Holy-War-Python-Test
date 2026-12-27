from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Radici tra le pietre"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("h", "*Chicco") >= 2 and c.pool("B"):
        c.move_many(c.many("h", 2, "*Chicco", True), "bottom")
        c.take(c.q.building)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_radici_tra_le_pietre_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_radici_tra_le_pietre_play": on_play}
