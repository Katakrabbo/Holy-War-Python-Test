from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ordine di sgombero"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.take(c.pick("Bb"))
    if a and c.owner(a) == c.i:
        c.inspire(4)
    elif a:
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ordine_di_sgombero_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ordine_di_sgombero_play": on_play}
