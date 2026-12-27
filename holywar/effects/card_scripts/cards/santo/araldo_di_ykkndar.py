from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Araldo di Ykknødar"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if min(c.p.sin, c.q.sin) > 40:
        c.search("Specchio di Ykknødar")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_araldo_di_ykkndar_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_araldo_di_ykkndar_enter": on_enter}
