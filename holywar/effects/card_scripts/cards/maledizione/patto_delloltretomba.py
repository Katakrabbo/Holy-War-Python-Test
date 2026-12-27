from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Patto dell’oltretomba"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.send(c.pick("s"))
    if a:
        c.call("Ade")
    if c.name(a) == "Persefone":
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_patto_delloltretomba_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_patto_delloltretomba_play": on_play}
