from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Esploratore del Labirinto"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Minotauro del Labirinto")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_esploratore_del_labirinto_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_esploratore_del_labirinto_enter": on_enter}
