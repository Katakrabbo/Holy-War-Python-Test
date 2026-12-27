CARD_NAME = "Portatrice di sale"


def when_on_sin_removed(c, value):
    if c.mine and c.once():
        c.buff(c.pool("s"), c.amount)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_sin_removed": when_on_sin_removed}
