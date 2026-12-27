from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Asura della riva occidentale"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Deva") and c.once(shared=True):
        c.call("Monte Mandara", "l")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_asura_della_riva_occidentale_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_asura_della_riva_occidentale_enter": on_enter}
