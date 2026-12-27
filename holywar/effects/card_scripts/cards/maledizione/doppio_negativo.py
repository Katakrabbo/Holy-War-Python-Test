from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Doppio negativo"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("F", lambda v: any((c.kind(t) == c.kind(v) for t in c.p.excommunicated)))
    if a:
        c.take(a)
        c.bottom(c.pick("x", lambda v: c.kind(v) == c.kind(a)))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_doppio_negativo_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_doppio_negativo_play": on_play}
