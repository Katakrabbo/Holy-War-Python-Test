CARD_NAME = "Campanelli suzu"


def when_on_blessing_played(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Kagura"):
        c.heal(3)
        c.sin(3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_blessing_played": when_on_blessing_played}
