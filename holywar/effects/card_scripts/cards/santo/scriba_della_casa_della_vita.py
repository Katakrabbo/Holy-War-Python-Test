from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Scriba della Casa della Vita"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    a = c.peek(1)
    if a and c.iscard(a[0], "*Piaga") and c.ask("Mandare " + c.name(a[0]) + " al cimitero?"):
        c.send(a[0])
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {
            "target": {"type": "source_card"},
            "effect": {"action": "resolve_scriba_della_casa_della_vita_enter"},
        }
    ],
}
ACTION_HANDLERS = {"resolve_scriba_della_casa_della_vita_enter": on_enter}
