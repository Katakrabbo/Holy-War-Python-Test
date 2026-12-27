from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Geshtinanna"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if not value and c.mine and (c.name(x) == "Dumuzi") and c.ask() and c.send(u):
        return c.save(x)


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    c.take(c.pick("g", "Porta del Kur", True))


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:prevent": when_prevent,
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
