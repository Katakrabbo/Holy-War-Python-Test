from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Inverno di tre anni"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if min(c.count("g", "S"), c.count("G", "S")) >= 3:
        c.buff(c.pool("aA"), 5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_inverno_di_tre_anni_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_inverno_di_tre_anni_play": on_play}
