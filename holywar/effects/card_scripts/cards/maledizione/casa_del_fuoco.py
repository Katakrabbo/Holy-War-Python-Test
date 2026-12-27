from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa del fuoco"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("A"), -3)
    c.buff(c.pool("a"), -1 if c.has("Casa del freddo", "g") else -3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_del_fuoco_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_del_fuoco_play": on_play}
