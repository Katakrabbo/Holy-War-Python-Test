CARD_NAME = "Orfeo di Argo"


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if x == u:
        a = c.pick("S")
        c.mute(a)
        c.buff(a, 0, -c.force(a), True)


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
