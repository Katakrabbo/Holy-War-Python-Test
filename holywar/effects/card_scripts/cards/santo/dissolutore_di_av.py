from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Dissolutore di Av"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    cards = c.types("x", 2)
    if len(cards) == 2:
        c.move_many(cards, "bottom")
        c.destroy(c.pick("Rr"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_dissolutore_di_av_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_dissolutore_di_av_enter": on_enter}
