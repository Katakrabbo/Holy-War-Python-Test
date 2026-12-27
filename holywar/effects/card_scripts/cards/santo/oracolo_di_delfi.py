from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Oracolo di Delfi"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.choose_top(5, True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_oracolo_di_delfi_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_oracolo_di_delfi_enter": on_enter}
