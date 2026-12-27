from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Taglio dei rifornimenti"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("D")
    if a and len(c.q.hand) >= 2 and c.as_side(c.j).ask("Scartare 2 carte per annullare la distruzione?"):
        c.move_many(c.as_side(c.j).many("h", 2), "g")
    else:
        c.destroy(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_taglio_dei_rifornimenti_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_taglio_dei_rifornimenti_play": on_play}
