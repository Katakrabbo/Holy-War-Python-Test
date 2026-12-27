from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sesta Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.ban(c.pick("S"))
    if c.distinct("g", "Porta del Kur") >= 4:
        c.call("Ereshkigal", "hl")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sesta_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sesta_porta_del_kur_play": on_play}
