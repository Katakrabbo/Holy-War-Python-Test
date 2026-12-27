from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Nome cancellato"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.pick("x", "S")
    if a:
        c.buff(c.pick("S"), -c.power(a))
        c.bottom(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_nome_cancellato_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_nome_cancellato_play": on_play}
