from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sasso vagante"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("Ss")
    c.buff(a, -4 if c.attacks(a) else -2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sasso_vagante_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sasso_vagante_play": on_play}
