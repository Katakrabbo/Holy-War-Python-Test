from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Víðarr, il silenzioso"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.has("Odino", "g"):
        return
    c.destroy(c.pick("S"))
    if c.has("Fenrir", "g"):
        c.heal(7)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_viarr_il_silenzioso_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_viarr_il_silenzioso_enter": on_enter}
