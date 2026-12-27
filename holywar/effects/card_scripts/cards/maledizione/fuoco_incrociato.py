from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fuoco incrociato"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("A")
    c.buff([a, c.back(a)], -3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fuoco_incrociato_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_fuoco_incrociato_play": on_play}
