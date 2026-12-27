CARD_NAME = "Cantatrice di lamentazioni"


def when_on_card_sent_to_graveyard(c, value):
    x = c.x
    if c.mine and c.origin == "hand" and c.iscard(x, "A"):
        c.heal(4)
        c.buff(c.pick("s"), 4)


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
