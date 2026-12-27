from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Chaac, portatore di pioggia"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("s"), 3)
    if c.has("*Chicco", "g"):
        c.destroy(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_chaac_portatore_di_pioggia_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_chaac_portatore_di_pioggia_enter": on_enter}
