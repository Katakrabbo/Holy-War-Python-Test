CARD_NAME = "Custode della forgia"


def when_on_card_played(c, value):
    x = c.x
    if c.mine and c.iscard(x, "A") and c.once():
        c.buff(c.pool("s"), 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_played": when_on_card_played}
