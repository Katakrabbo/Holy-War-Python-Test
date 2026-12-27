CARD_NAME = "Castore di Argo"


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "defense"):
        return
    if not c.once(shared=True):
        return
    c.buff(u, 0, c.power(u), True)
    c.buff(c.pool("s", "Polluce di Argo"), 0, 5, True)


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
