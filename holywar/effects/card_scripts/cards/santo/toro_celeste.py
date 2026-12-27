CARD_NAME = "Toro celeste"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.buff(c.pool("D"), -5)


def when_on_card_destroyed_on_field(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.sin(8)
    c.sin(8, False)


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
    "listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field,
}
