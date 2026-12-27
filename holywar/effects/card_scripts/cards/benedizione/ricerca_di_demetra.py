from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ricerca di Demetra"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Persefone", "Demetra"])
    if c.has("Seme di melagrana"):
        c.inspire(4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ricerca_di_demetra_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ricerca_di_demetra_play": on_play}
