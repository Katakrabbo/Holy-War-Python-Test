from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Richiamo di Ya-ner"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s", ["Ya-ner", "Gub-ner Antico"])
    if a:
        c.buff([a, c.token("Token Gub-ner")], 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_richiamo_di_ya_ner_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_richiamo_di_ya_ner_play": on_play}
