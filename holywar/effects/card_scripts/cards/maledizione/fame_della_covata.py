from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Fame della covata"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("S"), -3 * c.destroy_all(c.many("s", 2, "Token Gub-ner", upto=True)))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_fame_della_covata_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_fame_della_covata_play": on_play}
