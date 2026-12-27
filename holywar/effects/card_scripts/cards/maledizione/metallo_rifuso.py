from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Metallo rifuso"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("r")
    b = c.pick("R", lambda v: c.faith(v) <= c.faith(a))
    if a and b and c.destroy(a):
        c.destroy(b)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_metallo_rifuso_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_metallo_rifuso_play": on_play}
