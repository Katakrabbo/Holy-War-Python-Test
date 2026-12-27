from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Semina nella cenere"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.bottom(c.pick("h", "*Chicco")):
        c.shuffle()
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_semina_nella_cenere_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_semina_nella_cenere_play": on_play}
