from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Spiga di Eleusi"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if c.mine and c.origin in FIELD and c.iscard(x, "A"):
        c.add(u, "Spiga")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("A", "g") and c.spend("Spiga", 2, [u]):
        c.call("A", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_spiga_di_eleusi_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_spiga_di_eleusi_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Spiga") >= 2 and c.has("A", "g"))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
