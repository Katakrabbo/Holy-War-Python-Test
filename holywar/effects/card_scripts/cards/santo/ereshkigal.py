from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ereshkigal"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = len(c.move_many(c.many("g", 3, "Porta del Kur", True, True), "x"))
    c.destroy_all(c.many("F", n))


def when_activation_block(c, value):
    x = c.x
    if not c.mine and x in c.pool("S") and (c.distinct("x", "Porta del Kur") >= 5):
        return "Effetti dei Santi bloccati."


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ereshkigal_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ereshkigal_activate": on_activate}


def can_activate(c, value):
    return bool(c.has("Porta del Kur", "g") and c.pool("F"))


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:activation_block": when_activation_block}
