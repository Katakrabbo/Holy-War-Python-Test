from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vasuki"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick(
        "a",
        lambda v: c.iscard(v, ["Deva", "Asura"]) and c.has("Asura" if c.iscard(v, "Deva") else "Deva", "d"),
    )
    b = c.pick("d", "Asura" if c.iscard(a, "Deva") else "Deva")
    if c.swap(a, b):
        c.buff([a, b], 4, 4)
        c.add(c.pick("r"), "Nettare", 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vasuki_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_vasuki_activate": on_activate}
