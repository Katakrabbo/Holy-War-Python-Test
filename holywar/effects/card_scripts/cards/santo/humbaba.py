CARD_NAME = "Humbaba"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not c.target() == u:
        return
    c.buff(x, -5 if c.back(x) else -10)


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
