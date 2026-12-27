from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Draupnir"


def when_on_turn_start(c, value):
    u = c.u
    if not c.mine:
        return
    c.add(u, "Anello")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.spend("Anello", 2, [u]):
        c.take(c.pick("g", lambda a: c.iscard(a, "A") and c.rarity(a) <= 6))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_draupnir_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_draupnir_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.counters(u, "Anello") >= 2)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_turn_start": when_on_turn_start}
