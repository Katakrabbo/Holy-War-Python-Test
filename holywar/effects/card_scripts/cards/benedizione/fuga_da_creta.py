from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fuga da Creta"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    n = len(c.move_many(c.many("s", 2, upto=True), "h"))
    c.draw(n)
    c.inspire(3 * n)
    c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fuga_da_creta_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_fuga_da_creta_play": on_play}
