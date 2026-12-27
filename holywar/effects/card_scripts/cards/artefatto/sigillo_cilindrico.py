from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Sigillo cilindrico"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if x == u and c.origin == "hand":
        if c.pool("r") and c.ask("Aggiungere 4 segnalini Acqua?"):
            c.add(c.pick("r"), "Acqua", 4)
        else:
            c.search("Porta del Kur", "g")


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.send(u):
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_sigillo_cilindrico_activate"}}
    ],
    "activate_once_per_turn": False,
}
ACTION_HANDLERS = {"resolve_sigillo_cilindrico_activate": on_activate}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
