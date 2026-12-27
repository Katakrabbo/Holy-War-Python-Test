from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Debito saldato"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    a = c.types("g", 3)
    if len(a) == 3:
        c.move_many(a, "bottom")
        c.shuffle()
        c.heal(7)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_debito_saldato_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_debito_saldato_play": on_play}
