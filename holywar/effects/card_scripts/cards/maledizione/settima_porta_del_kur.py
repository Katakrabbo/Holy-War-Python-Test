from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Settima Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.distinct("g", lambda v: c.iscard(v, "Porta del Kur") and c.name(v) != "Settima Porta del Kur")
    if n >= 6:
        c.sin(5 * len(c.move_many(c.pool("F"), "x")))
    elif n >= 3:
        c.destroy_all(c.pool("S"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_settima_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_settima_porta_del_kur_play": on_play}
