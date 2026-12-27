from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Prima Porta del Kur"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(lambda v: c.iscard(v, "Porta del Kur") and c.name(v) != "Prima Porta del Kur")
    if c.has("Neti, custode delle porte"):
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_prima_porta_del_kur_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_prima_porta_del_kur_play": on_play}
