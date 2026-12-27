from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Viaggio oltre le acque della morte"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Enkidu", "g"):
        c.call("Gilgamesh", "hlg")
        c.call("Pianta della giovinezza", "lg")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_viaggio_oltre_le_acque_della_morte_play"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_viaggio_oltre_le_acque_della_morte_play": on_play}
