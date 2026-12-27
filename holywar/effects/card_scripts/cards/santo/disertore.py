CARD_NAME = "Disertore"


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.inspire(3)


def when_on_turn_end(c, value):
    u = c.u
    if not c.mine:
        return
    if c.count("s") == 1:
        c.take(u)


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
    "listen:on_this_card_kills_in_battle": when_on_this_card_kills_in_battle,
    "listen:on_turn_end": when_on_turn_end,
}
