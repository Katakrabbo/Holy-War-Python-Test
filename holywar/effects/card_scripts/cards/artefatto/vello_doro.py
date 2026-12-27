CARD_NAME = "Vello d’oro"


def when_strength(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Argonauta"):
        return value + 3 * c.distinct("s", "Argonauta")


def when_on_position_changed(c, value):
    x = c.x
    if c.mine and c.origin == "defense" and c.iscard(x, "Argonauta"):
        c.heal(4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:strength": when_strength, "listen:on_position_changed": when_on_position_changed}
