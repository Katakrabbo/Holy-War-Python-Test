from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Breccia nell’argine"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.spend("Acqua", 3, minimum=1)
    if n:
        c.buff(c.pick("S"), -3 * n)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_breccia_nellargine_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_breccia_nellargine_play": on_play}
