from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Adad, signore dei temporali"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    n = c.spend("Acqua", c.total("Acqua"), minimum=1)
    if n:
        before = c.count("S")
        c.buff(c.pool("S"), -2 * n)
        c.sin(4 * max(0, before - c.count("S")))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_adad_signore_dei_temporali_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_adad_signore_dei_temporali_enter": on_enter}
