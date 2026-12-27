from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Mercante di reliquie"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("h", "A", True)
    if a and c.once(shared=True) and c.send(a):
        c.call(lambda v: c.iscard(v, "A") and c.name(v) != c.name(a), "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_mercante_di_reliquie_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_mercante_di_reliquie_enter": on_enter}
