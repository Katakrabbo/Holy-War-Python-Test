CARD_NAME = "Arco di Rama"


def when_strength(c, value):
    x = c.x
    if c.mine and c.name(x) == "Rama":
        return value + 7


def when_on_this_card_kills_in_battle(c, value):
    x = c.x
    if c.mine and c.name(x) == "Rama":
        c.sin(c.power(c.data.get("victim")))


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
