from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kagura dei passi lievi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.has("Ame no Uzume"):
        c.search("Ame no Uzume", "lg")
    else:
        c.search(lambda v: c.iscard(v, "Kagura") and c.name(v) != "Kagura dei passi lievi")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kagura_dei_passi_lievi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_kagura_dei_passi_lievi_play": on_play}
