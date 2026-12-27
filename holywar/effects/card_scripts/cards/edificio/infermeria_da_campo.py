CARD_NAME = "Infermeria da campo"


def when_on_turn_end(c, value):
    if not c.mine:
        return
    c.buff(c.pool("d"), 3)


def when_on_position_changed(c, value):
    if c.mine and c.origin == "defense":
        c.heal(3)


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
    "listen:on_turn_end": when_on_turn_end,
    "listen:on_position_changed": when_on_position_changed,
}
