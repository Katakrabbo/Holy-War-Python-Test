from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Palazzo di Indraprastha"


def when_aura(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Pandava") and (c.distinct("sg", "Pandava") >= 2):
        return value + 4


def when_strength(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Pandava") and (c.distinct("sg", "Pandava") >= 3):
        return value + 4


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.distinct("sg", "Pandava") >= 4:
        c.call("Pandava", "g")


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
            "effect": {"action": "resolve_palazzo_di_indraprastha_activate"},
        }
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_palazzo_di_indraprastha_activate": on_activate}


def can_activate(c, value):
    return bool(c.distinct("sg", "Pandava") >= 4)


RULE_HOOKS = {
    "listen:can_activate": can_activate,
    "listen:aura": when_aura,
    "listen:strength": when_strength,
}
