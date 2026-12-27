from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Otto Immortali attraversano il mare"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    pair = c.many("s", 2, "Ba Xian", True)
    if len(pair) < 2:
        return
    c.take(c.pick("g", lambda a: c.iscard(a, "Ba Xian") and c.name(a) not in map(c.name, pair)))
    c.draw()
    c.draw(1, True)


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
            "effect": {"action": "resolve_otto_immortali_attraversano_il_mare_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_otto_immortali_attraversano_il_mare_play": on_play}
