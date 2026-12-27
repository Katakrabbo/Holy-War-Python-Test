from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Partita a dadi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.discard()
    c.as_side(c.j).discard()
    if c.iscard(a, "Pandava"):
        c.sin(6)
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_partita_a_dadi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_partita_a_dadi_play": on_play}
