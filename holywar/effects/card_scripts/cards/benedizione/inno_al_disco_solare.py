from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Inno al disco solare"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has(["Ra", "Khepri, sole nascente"]):
        c.buff(c.pool("s"), 6)
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_inno_al_disco_solare_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_inno_al_disco_solare_play": on_play}
