from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "I tre doni di Brokkr"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    names = ["Mjolnir", "Draupnir", "Gullinbursti"]
    if all((c.has(t, "fg") for t in names)):
        c.take(c.pick("g", names))
        c.buff(c.pool("s"), 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_i_tre_doni_di_brokkr_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_i_tre_doni_di_brokkr_play": on_play}
