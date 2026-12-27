CARD_NAME = "Yudhishthira, fratello Pandava"


def when_on_turn_end(c, value):
    if not c.mine:
        return
    n = c.distinct("sg", "Pandava")
    c.heal(3 * n)
    if n >= 3:
        c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_end": when_on_turn_end}
