from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Bende di fortuna"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s", lambda v: c.faith(v) <= 3)
    c.buff(a, 7)
    if a in c.p.defense and a:
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_bende_di_fortuna_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_bende_di_fortuna_play": on_play}
