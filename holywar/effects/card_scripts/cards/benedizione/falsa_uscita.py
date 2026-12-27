from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Falsa uscita"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.take(c.pick("s"))
    if a:
        c.take(c.pick("S", lambda v: c.faith(v) <= c.base(a)))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_falsa_uscita_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_falsa_uscita_play": on_play}
