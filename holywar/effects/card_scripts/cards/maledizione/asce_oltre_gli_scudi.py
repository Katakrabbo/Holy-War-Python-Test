from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Asce oltre gli scudi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if c.advanced():
        c.destroy(c.pick("Rr"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_asce_oltre_gli_scudi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_asce_oltre_gli_scudi_play": on_play}
