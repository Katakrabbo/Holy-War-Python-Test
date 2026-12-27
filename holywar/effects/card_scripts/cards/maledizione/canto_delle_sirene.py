from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Canto delle Sirene"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.move_many(c.many("S", 3 if c.has("Orfeo di Argo") else 1, distinct=True, upto=True), "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_canto_delle_sirene_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_canto_delle_sirene_play": on_play}
