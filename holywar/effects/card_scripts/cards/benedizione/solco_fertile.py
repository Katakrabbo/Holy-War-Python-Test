from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Solco fertile"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Seme di melagrana", "l")
    if c.has("Seme di melagrana", "g"):
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_solco_fertile_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_solco_fertile_play": on_play}
