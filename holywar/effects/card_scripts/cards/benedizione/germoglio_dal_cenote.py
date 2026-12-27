from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Germoglio dal cenote"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Cenote Sacro") and c.once(shared=True):
        c.call("*Chicco", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_germoglio_dal_cenote_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_germoglio_dal_cenote_play": on_play}
