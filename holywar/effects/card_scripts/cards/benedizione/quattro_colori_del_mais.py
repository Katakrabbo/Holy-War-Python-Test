from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Quattro colori del mais"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("g", "*Chicco") < 4:
        return
    a = c.many("g", 4, "*Chicco", True)
    b = c.many(a, 2)
    c.move_many(b, "h")
    c.move_many([v for v in a if v not in b], "bottom")
    c.shuffle()
    c.heal(6)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_quattro_colori_del_mais_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_quattro_colori_del_mais_play": on_play}
