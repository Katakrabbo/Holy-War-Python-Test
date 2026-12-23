CARD_NAME = "Ragazzo del campo di gioco"


def when_on_saint_defeated_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.top(c.pick("g", "Palla di caucciù", True))


SCRIPT = {
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_saint_defeated_in_battle": when_on_saint_defeated_in_battle}
