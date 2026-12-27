from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ishikoridome"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Yata no Kagami", "lg") and c.ask() and c.once(shared=True) and c.send(c.pick("hr", "A")):
        c.call("Yata no Kagami", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ishikoridome_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ishikoridome_enter": on_enter}
