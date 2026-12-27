from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Inganno di Mohini"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.spend("Nettare", 4):
        return
    a = c.many("S", 2, upto=True)
    for v in a:
        c.buff(v, 0, -c.force(v))
    if c.has("Mohini"):
        c.steal(c.pick(a))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_inganno_di_mohini_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_inganno_di_mohini_play": on_play}
