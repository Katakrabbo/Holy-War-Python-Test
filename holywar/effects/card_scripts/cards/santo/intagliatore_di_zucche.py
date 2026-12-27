from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Intagliatore di zucche"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Testa di zucca", "g") and c.discard("S"):
        c.search("Testa di zucca", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_intagliatore_di_zucche_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_intagliatore_di_zucche_enter": on_enter}
