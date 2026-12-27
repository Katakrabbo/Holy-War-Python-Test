from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Susanoo"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    if c.has("Yamata no Orochi"):
        if c.ask() and c.destroy(c.pick("s", "Yamata no Orochi")):
            c.destroy_all(c.pool("S"))
    elif c.pool("r") and c.ask():
        c.destroy_all(c.many("F", len(c.move_many(c.many("r", 2, upto=True), "g"))))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_susanoo_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_susanoo_enter": on_enter}
