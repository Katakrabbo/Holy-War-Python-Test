from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Hermes Psicopompo"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("g", "S")
    if c.name(a) == "Persefone" and c.ask("Evocare Persefone?"):
        c.summon(a)
    else:
        c.take(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_hermes_psicopompo_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_hermes_psicopompo_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("S", "g"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
