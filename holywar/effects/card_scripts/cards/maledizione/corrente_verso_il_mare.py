from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Corrente verso il mare"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    (c.ban if sum((r[3] for r in c.history("on_sin_removed"))) >= 5 else c.take)(c.pick("R"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_corrente_verso_il_mare_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_corrente_verso_il_mare_play": on_play}
