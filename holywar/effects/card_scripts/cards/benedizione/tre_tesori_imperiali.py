from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tre tesori imperiali"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if all((c.has(t) for t in ["Kusanagi", "Yata no Kagami", "Yasakani no Magatama"])):
        c.sin(3 * len(c.move_many(c.pool("SR"), "x")))
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tre_tesori_imperiali_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tre_tesori_imperiali_play": on_play}
