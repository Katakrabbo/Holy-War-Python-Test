from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tessitrice di Cnosso"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Filo di Arianna")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tessitrice_di_cnosso_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_tessitrice_di_cnosso_enter": on_enter}
