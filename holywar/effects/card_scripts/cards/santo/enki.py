from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Enki"


def when_on_turn_start(c, value):
    if not c.mine:
        return
    for v in c.pool("r"):
        c.add(v, "Acqua", 2)


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(["B", "M"], "g") and c.spend("Acqua", 3):
        c.search(["B", "M"], "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_enki_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_enki_activate": on_activate}


def can_activate(c, value):
    return bool(c.has(["B", "M"], "g") and c.total("Acqua") >= 3)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_turn_start": when_on_turn_start}
