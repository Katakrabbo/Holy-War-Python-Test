from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Prova superata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("g", "*Casa") >= 2:
        c.move_many(c.many("g", 2, "*Casa", True), "x")
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_prova_superata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_prova_superata_play": on_play}
