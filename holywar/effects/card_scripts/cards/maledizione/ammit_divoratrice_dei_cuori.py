from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ammit, divoratrice dei cuori"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.ban(c.pick("G", "S"))
    if c.base(a) >= 6:
        c.destroy(c.pick("R", optional=True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_ammit_divoratrice_dei_cuori_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_ammit_divoratrice_dei_cuori_play": on_play}
