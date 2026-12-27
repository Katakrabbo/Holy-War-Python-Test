CARD_NAME = "Heimdallr, guardiano del ponte"


def when_protected(c, value):
    u = c.u
    x = c.x
    if not c.mine and u in c.p.attack and (x in c.p.defense):
        return True


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "defense"):
        return
    c.destroy(c.pick("F"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:protected": when_protected, "listen:on_position_changed": when_on_position_changed}
