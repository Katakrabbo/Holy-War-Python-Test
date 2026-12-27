from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Covata incompleta"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.ban_top()
    if c.iscard(a, "S"):
        c.token("Token Gub-ner")
    elif a:
        c.take(c.pick("g", lambda v: c.iscard(v, "S") and c.rarity(v) <= 3))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_covata_incompleta_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_covata_incompleta_play": on_play}
