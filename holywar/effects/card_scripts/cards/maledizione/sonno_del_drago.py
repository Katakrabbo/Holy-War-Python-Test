from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sonno del drago"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has(["Giasone di Argo", "Medea di Colchide"]):
        c.call("Vello d’oro", "l")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sonno_del_drago_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sonno_del_drago_play": on_play}
