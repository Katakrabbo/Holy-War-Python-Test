from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tavoletta delle maree"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Vaso dell’Abzu", "Canale d’irrigazione", "Tempio di Eridu"])
    if c.total("Acqua"):
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tavoletta_delle_maree_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tavoletta_delle_maree_play": on_play}
