from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ritorno alla radice"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if len(c.p.hand) != len(c.q.hand):
        return
    c.bottom(c.pick("Rr"))
    c.draw()
    c.draw(1, True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ritorno_alla_radice_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ritorno_alla_radice_play": on_play}
