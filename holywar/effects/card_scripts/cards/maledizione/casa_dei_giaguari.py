from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Casa dei giaguari"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("Ss"), -4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_casa_dei_giaguari_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_casa_dei_giaguari_play": on_play}
