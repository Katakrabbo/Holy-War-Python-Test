from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tredici venti di Shamash"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pick("Ss"), 0, -13, True)
    if c.has("Shamash"):
        for v in c.pool("S"):
            c.mute(v)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tredici_venti_di_shamash_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_tredici_venti_di_shamash_play": on_play}
