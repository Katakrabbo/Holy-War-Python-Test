CARD_NAME = "Ascia dei cedri"


def when_strength(c, value):
    x = c.x
    if c.mine and c.back(x):
        return value + 4


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    if c.mine and c.name(c.data.get("victim")) == "Humbaba" and c.ask() and c.send(u):
        c.draw(3)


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
