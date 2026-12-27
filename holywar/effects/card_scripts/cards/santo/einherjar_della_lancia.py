CARD_NAME = "Einherjar della lancia"


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "defense"):
        return
    c.buff(c.pick("S"), -3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
