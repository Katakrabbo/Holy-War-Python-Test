from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Seme di melagrana"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.once(shared=True):
        return
    free = c.has(["Demetra", "Ade"]) and c.ask("Evocare direttamente Persefone?")
    c.send(u)
    c.call("Persefone", "hlg") if free else c.search("Persefone", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_seme_di_melagrana_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_seme_di_melagrana_activate": on_activate}


def can_activate(c, value):
    return bool(
        (str(c.i) + c.name(c.u) + ":") not in c.turn
        and (c.has("Persefone", "lg") or (c.has(["Demetra", "Ade"]) and c.has("Persefone", "h")))
    )


RULE_HOOKS = {
    "listen:can_activate": can_activate,
}
