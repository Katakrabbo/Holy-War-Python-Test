CARD_NAME = "Barelliere"


def when_after_battle(c, value):
    u = c.u
    if c.front(u) and c.front(u) == c.data.get("target"):
        c.buff(c.front(u), 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:after_battle": when_after_battle}
