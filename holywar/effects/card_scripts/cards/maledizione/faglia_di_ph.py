from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Faglia di Ph"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.p.building and c.pool("R"):
        c.ban(c.p.building)
        c.ban(c.pick("R"))
        c.sin(2 * c.count("x"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_faglia_di_ph_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_faglia_di_ph_play": on_play}
