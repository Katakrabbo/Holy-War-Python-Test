CARD_NAME = "Ramo di sakaki"


def when_on_blessing_played(c, value):
    x = c.x
    if c.mine and c.once():
        c.take(c.pick("g", "A", True))
        if c.iscard(x, "Kagura"):
            c.inspire(3)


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
