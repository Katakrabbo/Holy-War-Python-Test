from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Paradosso di Av"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.p.sin > 50 and c.count("x") >= 5:
        c.move_many(c.many("x", 5), "bottom")
        c.shuffle()
        c.draw(2)
        c.draw(2, True)
        c.sin(4)
        c.sin(4, False)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_paradosso_di_av_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_paradosso_di_av_play": on_play}
