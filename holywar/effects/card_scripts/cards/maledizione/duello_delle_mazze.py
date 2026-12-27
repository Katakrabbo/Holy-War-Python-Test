from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Duello delle mazze"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s")
    b = c.pick("S")
    n = c.force(a)
    m = c.force(b)
    if a and b:
        c.buff(b, -n)
        if c.name(a) == "Bhima, fratello Pandava":
            c.sin(n)
        else:
            c.buff(a, -m)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_duello_delle_mazze_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_duello_delle_mazze_play": on_play}
