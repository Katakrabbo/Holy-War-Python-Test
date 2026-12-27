CARD_NAME = "Abhimanyu"


def when_multi_attack(c, value):
    u = c.u
    x = c.x
    if x == u and c.count("a") == 1:
        return True


def when_on_turn_end(c, value):
    u = c.u
    if not c.mine:
        return
    if c.attacks(u) > 1:
        c.destroy(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:multi_attack": when_multi_attack, "listen:on_turn_end": when_on_turn_end}
