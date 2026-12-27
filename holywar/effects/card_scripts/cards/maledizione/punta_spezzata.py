from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Punta spezzata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.buff(c.pick("S"), 0, -3)
    if a and c.force(a) <= 0:
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_punta_spezzata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_punta_spezzata_play": on_play}
