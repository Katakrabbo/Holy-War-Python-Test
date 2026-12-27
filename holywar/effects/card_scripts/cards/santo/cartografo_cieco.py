from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Cartografo cieco"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    a = c.peek(5)
    b = c.types(a, 3, True)
    c.move_many(b, "h")
    c.move_many([v for v in a if v not in b], "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_cartografo_cieco_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_cartografo_cieco_enter": on_enter}
