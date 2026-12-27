from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Skuld, valchiria del destino"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("*Einherjar", "g", "h" if c.has("Valhalla") else "top")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_skuld_valchiria_del_destino_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_skuld_valchiria_del_destino_enter": on_enter}
