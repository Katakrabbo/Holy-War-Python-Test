CARD_NAME = "Mazza di Bhima"


def when_on_attack_declared(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Pandava"):
        c.buff(x, 0, 3)
        if c.name(x) == "Bhima, fratello Pandava":
            c.sin(5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_attack_declared": when_on_attack_declared}
