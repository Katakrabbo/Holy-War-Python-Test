from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Gub-ner di Prima Stirpe"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.destroy(c.pick("s", "Token Gub-ner")):
        c.destroy(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_gub_ner_di_prima_stirpe_activate"},
        }
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_gub_ner_di_prima_stirpe_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Token Gub-ner", "s"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
