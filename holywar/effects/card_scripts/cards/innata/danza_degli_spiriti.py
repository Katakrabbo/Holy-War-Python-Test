CARD_NAME = "Danza degli spiriti"


def when_on_blessing_played(c, value):
    if c.mine and c.once():
        c.draw()


def when_activation_block(c, value):
    x = c.x
    if c.mine and c.iscard(x, "M"):
        return "Non puoi giocare Maledizioni."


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
    "listen:on_blessing_played": when_on_blessing_played,
    "listen:activation_block": when_activation_block,
}
