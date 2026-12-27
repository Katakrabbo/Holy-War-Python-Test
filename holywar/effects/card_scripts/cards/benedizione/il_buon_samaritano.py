from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Il buon Samaritano"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("s")
    c.buff(a, 5)
    if a and (not c.back(a)):
        c.heal(5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_il_buon_samaritano_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_il_buon_samaritano_play": on_play}
