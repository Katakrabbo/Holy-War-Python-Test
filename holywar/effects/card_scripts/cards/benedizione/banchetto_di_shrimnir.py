from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Banchetto di Sæhrímnir"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(["Valhalla", "Fólkvangr"]) and c.distinct("g", "S") >= 3:
        c.move_many(c.many("g", 3, "S", True), "bottom")
        c.draw(2)
        c.heal(5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_banchetto_di_shrimnir_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_banchetto_di_shrimnir_play": on_play}
