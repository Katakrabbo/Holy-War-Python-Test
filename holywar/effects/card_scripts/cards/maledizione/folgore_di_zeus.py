from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Folgore di Zeus"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.pool("s") and c.pool("r") and c.p.building:
        c.move_many(c.types("F", 3, True), "x")
    else:
        c.destroy(c.pick("F"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_folgore_di_zeus_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_folgore_di_zeus_play": on_play}
