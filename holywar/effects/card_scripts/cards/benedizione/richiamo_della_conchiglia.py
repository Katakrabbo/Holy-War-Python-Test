from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Richiamo della conchiglia"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.search("Pandava")
    if a and c.has(lambda v: c.iscard(v, "Pandava") and c.name(v) != c.name(a), "s"):
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_richiamo_della_conchiglia_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_richiamo_della_conchiglia_play": on_play}
