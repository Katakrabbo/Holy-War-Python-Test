from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Giara di sake"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.pool("s") and c.ask("Pescare una carta?"):
        c.send(u)
        c.draw()
    elif c.pool("S"):
        c.send(u)
        c.buff(c.pick("S"), 0, -4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_giara_di_sake_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_giara_di_sake_activate": on_activate}
