from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Freccia infallibile"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("a")
    b = c.pick("S")
    if c.name(a) == "Rama" and c.ban(b):
        c.sin(c.force(a))
    else:
        c.buff(b, -c.force(a))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_freccia_infallibile_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_freccia_infallibile_play": on_play}
