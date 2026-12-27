from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Bagliore dello specchio"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Amaterasu"):
        c.sin(5 * len(c.move_many(c.many("F", c.distinct("x", "Kagura")), "x")))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_bagliore_dello_specchio_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_bagliore_dello_specchio_play": on_play}
