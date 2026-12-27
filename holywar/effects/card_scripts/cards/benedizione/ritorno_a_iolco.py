from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ritorno a Iolco"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Vello d’oro") and c.has("Argo, nave parlante"):
        c.move_many(c.many("F", c.distinct("s", "Argonauta")), "bottom")
        c.buff(c.pool("s", "Argonauta"), 0, 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ritorno_a_iolco_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ritorno_a_iolco_play": on_play}
