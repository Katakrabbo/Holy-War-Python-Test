from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Decreto sulla tavoletta"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.discard("A"):
        c.search(lambda v: c.iscard(v, "S") and c.rarity(v) <= 6)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_decreto_sulla_tavoletta_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_decreto_sulla_tavoletta_play": on_play}
