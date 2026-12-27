CARD_NAME = "Bhima, fratello Pandava"


def when_strength(c, value):
    u = c.u
    x = c.x
    if x == u:
        return value + 3 * c.distinct(
            "sg", lambda a: c.iscard(a, "Pandava") and c.name(a) != "Bhima, fratello Pandava"
        )


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.destroy(c.pick("RB"))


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
