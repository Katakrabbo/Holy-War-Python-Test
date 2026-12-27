from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Crollo del Labirinto"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.send(c.p.building)
    if a:
        c.destroy_all(c.many("R", 2, upto=True))
    if c.name(a) == "Labirinto di Cnosso":
        c.call("Teseo", "l")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_crollo_del_labirinto_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_crollo_del_labirinto_play": on_play}
