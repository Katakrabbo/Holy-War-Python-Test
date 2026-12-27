from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Il pieno si svuota"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if len(c.q.hand) >= len(c.p.hand) + 2:
        c.buff(c.pick("S"), -4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_il_pieno_si_svuota_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_il_pieno_si_svuota_play": on_play}
