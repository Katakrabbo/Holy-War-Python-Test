from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Skíðblaðnir"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.once(shared=True):
        return
    a = c.pick("s")
    b = c.pick("s", lambda v: v != a)
    if a and b:
        c.take(u)
        c.exchange(a, b)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_skiblanir_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_skiblanir_activate": on_activate}


def can_activate(c, value):
    return bool((str(c.i) + c.name(c.u) + ":") not in c.turn and (c.count("s") >= 2))


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
