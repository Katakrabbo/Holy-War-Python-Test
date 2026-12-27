from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ganesha"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    if c.pool("R"):
        c.destroy(c.pick("R"))
    elif c.ask():
        c.search("E")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ganesha_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ganesha_enter": on_enter}
