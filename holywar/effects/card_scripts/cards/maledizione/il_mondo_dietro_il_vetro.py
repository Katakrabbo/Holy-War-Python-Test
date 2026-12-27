from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Il mondo dietro il vetro"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not (c.pool("f") and c.pool("F")):
        return
    c.ban(c.pick("f"))
    c.ban(c.pick("F"))
    c.ban(u)
    if c.count("x") >= 8:
        c.move_many(c.many("x", 8), "bottom")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_il_mondo_dietro_il_vetro_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_il_mondo_dietro_il_vetro_play": on_play}
