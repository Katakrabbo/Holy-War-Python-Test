from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Demolizione controllata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    a = c.pick("f")
    if a and c.destroy(a):
        c.destroy_all(c.many("F", 2, lambda v: c.kind(v) == c.kind(a), upto=True))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_demolizione_controllata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_demolizione_controllata_play": on_play}
