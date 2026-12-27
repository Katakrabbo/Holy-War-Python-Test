CARD_NAME = "Gemma Kaustubha"


def when_require(c, value):
    return not c.has("Gemma Kaustubha")


def when_strength(c, value):
    x = c.x
    if c.mine and c.iscard(x, ["Deva", "Asura"]):
        return value + c.total("Nettare")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:require": when_require, "listen:strength": when_strength}
