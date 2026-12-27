from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Misogi della cascata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.ban(c.pick("g", "M")):
        c.heal(5)
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_misogi_della_cascata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_misogi_della_cascata_play": on_play}
