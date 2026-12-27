from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Piena del fiume Hi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.sin(3 * c.destroy_all([a for a in c.pool("S") if c.force(a) < c.power(a)]))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_piena_del_fiume_hi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_piena_del_fiume_hi_play": on_play}
