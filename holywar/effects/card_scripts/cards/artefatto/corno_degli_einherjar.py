CARD_NAME = "Corno degli Einherjar"


def when_on_position_changed(c, value):
    x = c.x
    if c.mine and c.origin == "defense" and c.once():
        c.buff(x, 0, 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
