CARD_NAME = "Dorso dello Specchio"


def when_ban_top(c, value):
    if c.mine and (not value) and (len(c.p.deck) > 1) and c.ask() and c.once():
        return c.p.deck[0]


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:ban_top": when_ban_top}
