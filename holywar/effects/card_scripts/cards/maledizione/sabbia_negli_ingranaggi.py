from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sabbia negli ingranaggi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.destroy_all(c.many("F", c.count("f", "*Piramide")))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sabbia_negli_ingranaggi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_sabbia_negli_ingranaggi_play": on_play}
