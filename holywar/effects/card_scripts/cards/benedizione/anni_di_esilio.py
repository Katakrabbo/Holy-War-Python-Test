from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Anni di esilio"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.discard("Pandava")
    if a:
        c.draw(3)
        if c.ask():
            c.search(lambda v: c.iscard(v, "Pandava") and c.name(v) != c.name(a), "l", "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_anni_di_esilio_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_anni_di_esilio_play": on_play}
