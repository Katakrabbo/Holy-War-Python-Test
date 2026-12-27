from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Seconda Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("Ss"), -4)
    if c.has("Prima Porta del Kur", "g"):
        c.destroy(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_seconda_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_seconda_porta_del_kur_play": on_play}
