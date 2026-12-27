from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Rogo funebre di Baldr"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.ban(c.pick("r")):
        c.draw(2 if c.has("Baldr", "g") else 1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_rogo_funebre_di_baldr_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_rogo_funebre_di_baldr_play": on_play}
