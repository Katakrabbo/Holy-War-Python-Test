from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Consiglio sul carro"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Krishna, auriga di Arjuna") and c.has("Arjuna, fratello Pandava"):
        c.call("Gandiva", "lg")
    else:
        c.search(["Krishna, auriga di Arjuna", "Arjuna, fratello Pandava"], "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_consiglio_sul_carro_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_consiglio_sul_carro_play": on_play}
