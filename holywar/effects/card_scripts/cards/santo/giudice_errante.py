from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Giudice errante"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.heal(max(0, (c.p.sin - c.q.sin) // 2))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_giudice_errante_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_giudice_errante_enter": on_enter}
