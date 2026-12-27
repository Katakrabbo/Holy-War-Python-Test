from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Apertura della bocca"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.ban(c.pick("g", "Rito Funebre")):
        return
    a = c.take(c.pick("g", "S"))
    c.heal(4)
    if c.name(a) == "Osiride":
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_apertura_della_bocca_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_apertura_della_bocca_play": on_play}
