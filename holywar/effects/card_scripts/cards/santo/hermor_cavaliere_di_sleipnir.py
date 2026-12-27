from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Hermóðr, cavaliere di Sleipnir"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.has("Baldr", "g") and c.ask() and c.discard():
        c.search("Baldr", "g")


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
            "effect": {"action": "resolve_hermor_cavaliere_di_sleipnir_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_hermor_cavaliere_di_sleipnir_enter": on_enter}
