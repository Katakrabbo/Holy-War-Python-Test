from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa del freddo"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("Ss"), -2 if c.has("Casa dell’oscurità", "g") else 0, -2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_del_freddo_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_del_freddo_play": on_play}
