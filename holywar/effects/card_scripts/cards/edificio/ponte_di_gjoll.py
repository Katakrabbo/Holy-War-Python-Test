CARD_NAME = "Ponte di Gjöll"


def when_on_to_hand(c, value):
    x = c.x
    if c.mine and c.origin == "graveyard" and c.iscard(x, "S") and c.once():
        c.paid_call(x, (c.base(x) + 1) // 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_to_hand": when_on_to_hand}
