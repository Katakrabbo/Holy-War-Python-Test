CARD_NAME = "Flauto di Han Xiangzi"


def when_on_card_sent_to_graveyard(c, value):
    x = c.x
    if c.mine and c.origin == "hand" and c.iscard(x, "Ba Xian") and c.once() and c.ask():
        c.top(x)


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
