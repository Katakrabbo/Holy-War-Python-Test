from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Chicco di mais nero"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    a = c.many("s", 6, "*Chicco", upto=True) if c.ask() else []
    c.buff(c.pool("S"), -2 * c.destroy_all(a))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
