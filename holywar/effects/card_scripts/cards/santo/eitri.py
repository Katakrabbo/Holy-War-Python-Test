from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Eitri"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.has("Brokkr"):
        return
    a = c.discard()
    if a:
        c.take(c.pick("g", lambda v: c.iscard(v, "A") and v != a))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_eitri_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_eitri_activate": on_activate}
