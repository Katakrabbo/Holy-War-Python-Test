from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Terra sterile"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.send(c.pick("r"))
    if a:
        c.buff(c.pool("A" if c.name(a) == "Seme di melagrana" else "Aa"), -4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_terra_sterile_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_terra_sterile_play": on_play}
