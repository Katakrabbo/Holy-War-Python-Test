CARD_NAME = "Tsukuyomi"


def when_on_blessing_played(c, value):
    if c.mine and c.once("bless"):
        c.take(c.pick("g", "M", True))


def when_on_curse_played(c, value):
    if c.mine and c.once("curse"):
        c.heal(5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:on_blessing_played": when_on_blessing_played,
    "listen:on_curse_played": when_on_curse_played,
}
