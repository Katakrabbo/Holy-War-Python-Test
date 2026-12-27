from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sogno della farfalla"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.take(c.pick("d"))
    if c.name(a) == "Zhuangzi, Sognatore delle Farfalle":
        c.draw()
        c.inspire(6)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sogno_della_farfalla_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sogno_della_farfalla_play": on_play}
