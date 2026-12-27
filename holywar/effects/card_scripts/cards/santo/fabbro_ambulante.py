from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fabbro ambulante"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.pool("r"):
        c.buff(c.pick("r"), 4)
    else:
        c.take(c.pick("g", "A", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fabbro_ambulante_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_fabbro_ambulante_enter": on_enter}
