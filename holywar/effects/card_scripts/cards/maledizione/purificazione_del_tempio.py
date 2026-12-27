from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Purificazione del Tempio"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.p.building:
        (c.destroy if c.has("Elemosina", "g") else c.take)(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_purificazione_del_tempio_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_purificazione_del_tempio_play": on_play}
