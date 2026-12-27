from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Muro di scudi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    pair = c.many("a", 2)
    if len(pair) == 2:
        c.buff(pair, 5 if all(map(c.back, pair)) else 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_muro_di_scudi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_muro_di_scudi_play": on_play}
