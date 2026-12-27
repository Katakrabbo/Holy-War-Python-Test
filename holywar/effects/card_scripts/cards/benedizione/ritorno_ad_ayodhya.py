from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ritorno ad Ayodhya"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.has("Rama") and c.has("Sita"):
        c.call("Lakshmana", "hlg")
        c.call("Arco di Rama", "hlg")
        c.heal(10)
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ritorno_ad_ayodhya_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_ritorno_ad_ayodhya_play": on_play}
