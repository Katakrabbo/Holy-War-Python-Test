from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Erosione della roccia"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.pick("h", "Ba Xian"):
        c.destroy_all([a for a in c.pool("R") if c.faith(a) < 2 + c.distinct("g", "Ba Xian")])


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_erosione_della_roccia_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_erosione_della_roccia_play": on_play}
