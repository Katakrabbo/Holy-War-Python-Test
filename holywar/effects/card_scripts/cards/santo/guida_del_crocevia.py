from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Guida del crocevia"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.peek(3)
    b = c.send(c.pick(a, lambda v: c.iscard(v, "M") and c.iscard(v, "*Casa"), True))
    c.order([v for v in a if v != b])


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_guida_del_crocevia_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_guida_del_crocevia_enter": on_enter}
