from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Richiamo dei gemelli"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("h", ["Hunahpu", "Ixbalanque"])
    if a:
        c.search("Ixbalanque" if c.name(a) == "Hunahpu" else "Hunahpu")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_richiamo_dei_gemelli_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_richiamo_dei_gemelli_play": on_play}
