from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Volo della colomba"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Giasone di Argo", "Argo, nave parlante"])
    if c.has("Argonauta", "s"):
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_volo_della_colomba_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_volo_della_colomba_play": on_play}
