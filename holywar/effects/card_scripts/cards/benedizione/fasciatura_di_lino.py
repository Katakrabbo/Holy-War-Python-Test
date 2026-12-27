from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fasciatura di lino"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("sS"), 3)
    if c.has("Anubi"):
        c.take(c.pick("g", "Mummificazione", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fasciatura_di_lino_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_fasciatura_di_lino_play": on_play}
