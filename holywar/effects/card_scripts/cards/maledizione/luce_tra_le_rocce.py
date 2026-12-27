from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Luce tra le rocce"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.destroy_all(c.many("R", c.count("g", "Kagura") // 2))
    if c.has("Yata no Kagami"):
        c.draw(n)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_luce_tra_le_rocce_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_luce_tra_le_rocce_play": on_play}
