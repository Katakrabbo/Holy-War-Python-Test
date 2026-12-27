from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vicolo cieco"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("Aa", lambda v: not c.back(v))
    c.ban(a) if c.has("Labirinto di Cnosso") else c.buff(a, -5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vicolo_cieco_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_vicolo_cieco_play": on_play}
