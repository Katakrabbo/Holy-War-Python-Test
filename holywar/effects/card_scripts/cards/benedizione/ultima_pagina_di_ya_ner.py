from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ultima pagina di Ya-ner"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.ban(c.pick("g", "Libro di Ya-ner")):
        c.token("Token Gub-ner")
        c.ask() and c.token("Token Gub-ner")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ultima_pagina_di_ya_ner_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ultima_pagina_di_ya_ner_play": on_play}
