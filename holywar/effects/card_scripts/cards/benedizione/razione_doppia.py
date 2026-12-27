from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Razione doppia"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pair()
    if a and c.discard():
        c.buff(a, 5, 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_razione_doppia_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_razione_doppia_play": on_play}
