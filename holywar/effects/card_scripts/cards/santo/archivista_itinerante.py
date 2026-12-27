from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Archivista itinerante"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    a = c.many("g", 3, upto=True)
    c.move_many(a, "bottom")
    c.shuffle()
    if len(set(map(c.kind, a))) == 3:
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_archivista_itinerante_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_archivista_itinerante_enter": on_enter}
