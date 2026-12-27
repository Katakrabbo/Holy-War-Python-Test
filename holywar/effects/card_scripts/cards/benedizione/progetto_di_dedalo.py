from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Progetto di Dedalo"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Dedalo", "Arianna", "Teseo"], "l", "f" if c.has("Labirinto di Cnosso") and c.ask() else "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_progetto_di_dedalo_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_progetto_di_dedalo_play": on_play}
