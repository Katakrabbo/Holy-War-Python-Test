from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Febbre di Kah"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.buff(c.pick("Ss"), 3)
    if c.faith(a) >= 10:
        c.destroy(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_febbre_di_kah_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_febbre_di_kah_play": on_play}
