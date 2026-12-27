CARD_NAME = "Lakshmana"


def when_protected(c, value):
    u = c.u
    x = c.x
    if not c.mine and x and (c.front(u) == x):
        return True


def when_prevent(c, value):
    u = c.u
    x = c.x
    if not value and c.mine and (c.name(x) == "Rama") and c.ask() and c.destroy(u):
        return c.save(x, c.base(x))


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:protected": when_protected, "listen:prevent": when_prevent}
