CARD_NAME = "Sarasvati"


def when_on_card_sent_to_graveyard(c, value):
    x = c.x
    if c.mine and c.origin == "hand" and c.once():
        c.take(c.pick("g", lambda v: c.iscard(v, "B") and c.name(v) != c.name(x), True))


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
