from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Yasakani no Magatama"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.discard("A"):
        c.call(["Yata no Kagami", "Kusanagi"], "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_yasakani_no_magatama_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_yasakani_no_magatama_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("A", "h"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
