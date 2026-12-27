CARD_NAME = "Porto di Iolco"


def when_on_position_changed(c, value):
    x = c.x
    if c.mine and c.origin == "attack" and c.iscard(x, "Argonauta") and c.once() and c.ask():
        c.call(lambda v: c.iscard(v, "Argonauta") and c.name(v) != c.name(x), "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
