from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Patto di Av"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.sin(3, False)
    c.take(c.pick("g", lambda a: c.iscard(a, ["A", "E"]) and c.rarity(a) <= 4))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_patto_di_av_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_patto_di_av_play": on_play}
