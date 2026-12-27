CARD_NAME = "Picchiere di leva"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not c.target() == u:
        return
    c.buff(x, -4 if c.force(x) > c.force(u) else -2)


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
