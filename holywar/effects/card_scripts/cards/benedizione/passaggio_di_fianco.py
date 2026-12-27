from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Passaggio di fianco"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick(c.equipped("Palla di caucciù"))
    if not a or not c.once(shared=True):
        return
    b = c.pick("s", lambda v: v != c.host(a))
    if b and c.take(a):
        c.as_source(a).attach(b, 2, 2)
        c.buff(b, 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_passaggio_di_fianco_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_passaggio_di_fianco_play": on_play}
