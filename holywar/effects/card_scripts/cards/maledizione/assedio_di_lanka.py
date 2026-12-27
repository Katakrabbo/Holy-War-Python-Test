from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Assedio di Lanka"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Ponte verso Lanka"):
        n = c.destroy_all(c.many("F", c.distinct("sg", "Vanara")))
        c.buff(c.pool("s", "Vanara"), 0, 2 * n, True)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_assedio_di_lanka_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_assedio_di_lanka_play": on_play}
