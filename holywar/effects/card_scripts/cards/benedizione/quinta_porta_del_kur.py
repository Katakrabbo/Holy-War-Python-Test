from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Quinta Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.distinct("g", "Porta del Kur")
    c.heal(3 * n)
    if n >= 3:
        c.call(["Dumuzi", "Inanna"], "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_quinta_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_quinta_porta_del_kur_play": on_play}
