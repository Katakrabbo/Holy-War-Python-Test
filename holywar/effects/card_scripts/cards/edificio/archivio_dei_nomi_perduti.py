CARD_NAME = "Archivio dei nomi perduti"


def when_cost(c, value):
    x = c.x
    if c.mine and c.iscard(x, "S") and (not c.played("S")) and c.has(c.name(x), "x"):
        return max(1, value - 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:cost": when_cost}
