from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Thot, scriba del giudizio"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.peek(3)
    b = c.take(c.pick(a))
    c.send(c.pick([v for v in a if v != b]))
    c.shuffle()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_thot_scriba_del_giudizio_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_thot_scriba_del_giudizio_enter": on_enter}
