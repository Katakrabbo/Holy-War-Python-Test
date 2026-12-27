CARD_NAME = "Cacciatore delle steppe"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    a = c.target()
    if a and c.force(a) > c.force(u):
        c.battle_bonus(u, c.force(a) - c.force(u) + 3)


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
