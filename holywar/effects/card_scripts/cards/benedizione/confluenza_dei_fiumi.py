from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Confluenza dei fiumi"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.transfer("Acqua", double=True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_confluenza_dei_fiumi_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_confluenza_dei_fiumi_play": on_play}
