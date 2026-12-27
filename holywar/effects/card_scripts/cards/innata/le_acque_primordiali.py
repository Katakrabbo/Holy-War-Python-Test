CARD_NAME = "Le acque primordiali"


def when_counter_amount(c, value):
    if c.mine:
        return 2 * value


def when_on_turn_end(c, value):
    if not c.mine:
        return
    c.decay()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:counter_amount": when_counter_amount, "listen:on_turn_end": when_on_turn_end}
