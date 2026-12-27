from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Marea di impurità"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.count("x", "M") >= 3:
        c.move_many(c.many("x", 3, "M"), "bottom")
        c.shuffle()
        c.sin(4 * c.destroy_all(c.many("F", 3, upto=True)))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_marea_di_impurita_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_marea_di_impurita_play": on_play}
