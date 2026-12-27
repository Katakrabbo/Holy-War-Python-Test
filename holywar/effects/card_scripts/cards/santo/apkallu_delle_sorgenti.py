from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Apkallu delle sorgenti"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    for v in c.pool("r"):
        c.add(v, "Acqua", 2)
    if c.count("r") >= 3:
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_apkallu_delle_sorgenti_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_apkallu_delle_sorgenti_enter": on_enter}
