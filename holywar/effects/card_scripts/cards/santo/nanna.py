CARD_NAME = "Nanna"


def when_strength(c, value):
    u = c.u
    x = c.x
    if x == u and c.has("Baldr", "g"):
        return value + 3


def when_on_this_card_leaves_field(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.heal(3)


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
    "listen:strength": when_strength,
    "listen:on_this_card_leaves_field": when_on_this_card_leaves_field,
}
