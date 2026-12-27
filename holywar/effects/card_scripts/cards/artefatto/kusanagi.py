CARD_NAME = "Kusanagi"


def when_strength(c, value):
    x = c.x
    if c.mine and c.name(x) == "Susanoo":
        return value + 8


def when_on_this_card_kills_in_battle(c, value):
    if c.mine:
        c.destroy(c.pick("F"))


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
    "listen:strength": when_strength,
    "listen:on_this_card_kills_in_battle": when_on_this_card_kills_in_battle,
}
