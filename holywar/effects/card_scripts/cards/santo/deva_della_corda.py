CARD_NAME = "Deva della corda"


def when_on_enter_field(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Asura"):
        c.add(c.pick("r"), "Nettare", 2)
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_enter_field": when_on_enter_field}
