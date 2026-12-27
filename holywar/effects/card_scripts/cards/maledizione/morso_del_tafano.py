from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Morso del tafano"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.sin(5)
    if c.has("Loki"):
        c.destroy(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_morso_del_tafano_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_morso_del_tafano_play": on_play}
