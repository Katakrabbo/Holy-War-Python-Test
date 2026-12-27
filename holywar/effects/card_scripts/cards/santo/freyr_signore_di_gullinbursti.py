CARD_NAME = "Freyr, signore di Gullinbursti"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.buff(u, 0, c.faith(u))


def when_after_battle(c, value):
    u = c.u
    x = c.x
    if x == u:
        c.buff(u, -5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:on_attack_declared": when_on_attack_declared,
    "listen:after_battle": when_after_battle,
}
