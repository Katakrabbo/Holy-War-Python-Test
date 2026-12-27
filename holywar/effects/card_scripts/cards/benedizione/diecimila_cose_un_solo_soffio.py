from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Diecimila cose, un solo soffio"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not (c.has("Guardiano dello Yin") and c.has("Guardiana dello Yang")):
        return
    c.draw(max(0, 5 - len(c.p.hand)))
    c.heal(2 * c.draw(max(0, 5 - len(c.q.hand)), True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_diecimila_cose_un_solo_soffio_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_diecimila_cose_un_solo_soffio_play": on_play}
