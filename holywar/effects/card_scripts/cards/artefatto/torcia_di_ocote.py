CARD_NAME = "Torcia di ocote"


def when_on_curse_played(c, value):
    x = c.x
    if c.mine and c.iscard(x, "*Casa") and c.once():
        c.reveal(1, "M", dest="g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_curse_played": when_on_curse_played}
