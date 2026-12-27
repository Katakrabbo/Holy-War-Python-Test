from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Quarta Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("g", "Porta del Kur") >= 2:
        c.destroy_all(c.pool("R"))
    else:
        c.destroy(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_quarta_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_quarta_porta_del_kur_play": on_play}
