from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Pietra del ponte"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if not c.once(shared=True):
        return
    c.send(u)
    if c.has("Ponte verso Lanka"):
        c.draw(2)
        c.inspire(3)
    else:
        c.search("Ponte verso Lanka", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_pietra_del_ponte_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_pietra_del_ponte_activate": on_activate}
