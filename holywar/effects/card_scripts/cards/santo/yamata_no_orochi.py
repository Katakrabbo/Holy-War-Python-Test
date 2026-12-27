CARD_NAME = "Yamata no Orochi"


def when_on_card_destroyed_on_field(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    if c.ask():
        c.call("Kusanagi", "hlg")
    if c.has("Susanoo"):
        c.buff(c.pool("s"), 5)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field}
