from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Diluvio di Shuruppak"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.spend("Acqua", 8):
        c.destroy_all(c.pool("S" if c.has("Utnapishtim") else "Ss"))
        c.call("Adad, signore dei temporali", "hl")
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_diluvio_di_shuruppak_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_diluvio_di_shuruppak_play": on_play}
