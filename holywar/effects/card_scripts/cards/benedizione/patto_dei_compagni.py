from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Patto dei compagni"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    a = c.pick("h", ["Gilgamesh", "Enkidu"])
    if a:
        b = c.search("Enkidu" if c.name(a) == "Gilgamesh" else "Gilgamesh", "lg")
        c.summon(c.pick([a, b], optional=True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_patto_dei_compagni_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_patto_dei_compagni_play": on_play}
