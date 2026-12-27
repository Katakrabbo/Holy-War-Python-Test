from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Rinascita dopo il fuoco"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.ban(c.pick("g", "Incendio")):
        c.move_many(c.many("g", 2, lambda a: c.iscard(a, "S") and c.iscard(a, "*Albero"), True, True), "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_rinascita_dopo_il_fuoco_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_rinascita_dopo_il_fuoco_play": on_play}
