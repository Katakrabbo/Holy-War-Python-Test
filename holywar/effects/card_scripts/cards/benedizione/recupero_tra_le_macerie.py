from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Recupero tra le macerie"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.pool("br") and c.ask():
        c.call("E", "g")
    else:
        c.search("E", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_recupero_tra_le_macerie_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_recupero_tra_le_macerie_play": on_play}
