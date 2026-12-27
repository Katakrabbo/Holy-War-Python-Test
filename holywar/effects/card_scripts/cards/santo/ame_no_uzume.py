from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ame no Uzume"


def when_on_blessing_played(c, value):
    u = c.u
    x = c.x
    if c.mine and c.iscard(x, "Kagura"):
        c.add(u, "Danza")
        c.draw()


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Grotta celeste", "lg") and (not c.p.building) and c.spend("Danza", 2, [u]):
        c.call("Grotta celeste", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ame_no_uzume_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_ame_no_uzume_activate": on_activate}


def can_activate(c, value):
    u = c.u
    return bool(c.has("Grotta celeste", "lg") and not c.p.building and c.counters(u, "Danza") >= 2)


RULE_HOOKS = {"listen:can_activate": can_activate, "listen:on_blessing_played": when_on_blessing_played}
