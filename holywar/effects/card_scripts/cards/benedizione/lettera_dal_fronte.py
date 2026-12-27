from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Lettera dal fronte"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if any((c.iscard(r[2], "S") and r[4] in FIELD for r in c.history("on_card_sent_to_graveyard"))):
        c.draw(3)
        c.top(c.pick("h"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_lettera_dal_fronte_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_lettera_dal_fronte_play": on_play}
