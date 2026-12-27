CARD_NAME = "Picchio della corteccia"


def when_extra_attack(c, value):
    u = c.u
    x = c.x
    if x == u and c.attacks(u) < 2:
        return True


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:extra_attack": when_extra_attack}
