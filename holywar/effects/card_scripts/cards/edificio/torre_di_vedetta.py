CARD_NAME = "Torre di vedetta"


def when_on_turn_start(c, value):
    if not c.mine:
        return
    a = c.peek(5)
    b = c.many(a, 2)
    c.move_many(b, "bottom")
    c.order([v for v in a if v not in b])


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_start": when_on_turn_start}
