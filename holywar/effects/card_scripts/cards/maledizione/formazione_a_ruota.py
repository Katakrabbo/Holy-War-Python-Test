from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Formazione a ruota"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.buff(c.pool("S") if c.has("Abhimanyu") else c.pick("S"), -3 * c.distinct("sg", "Pandava"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_formazione_a_ruota_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_formazione_a_ruota_play": on_play}
