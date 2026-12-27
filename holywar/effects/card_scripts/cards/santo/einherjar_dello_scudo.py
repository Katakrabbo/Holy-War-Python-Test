CARD_NAME = "Einherjar dello scudo"


def when_battle_damage(c, value):
    u = c.u
    if c.front(u) == c.data["target"]:
        return max(0, value - 1)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:battle_damage": when_battle_damage}
