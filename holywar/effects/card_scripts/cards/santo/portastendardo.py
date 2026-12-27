CARD_NAME = "Portastendardo"


def when_strength(c, value):
    u = c.u
    x = c.x
    if x and c.front(u) == x:
        return value + 4


def when_protected(c, value):
    u = c.u
    x = c.x
    if c.front(u) == x and c.enemy_curse():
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
RULE_HOOKS = {"listen:strength": when_strength, "listen:protected": when_protected}
