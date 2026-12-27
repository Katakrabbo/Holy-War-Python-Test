from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vortice del Mandara"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.spend("Nettare", 2):
        c.destroy_all(c.many("RB", 2 if c.has("Vasuki") else 1, upto=True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vortice_del_mandara_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_vortice_del_mandara_play": on_play}
