from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Inventario"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.peek(5)
    b = c.move_many(c.many(a, 2, "A", True, True), "h")
    c.order([v for v in a if v not in b], False)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_inventario_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_inventario_play": on_play}
