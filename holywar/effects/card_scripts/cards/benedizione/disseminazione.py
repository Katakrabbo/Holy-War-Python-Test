from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Disseminazione"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.token("Token Albero")
    if a and c.has("Incendio", "fF"):
        c.destroy(a)
        c.reveal(1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_disseminazione_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_disseminazione_play": on_play}
