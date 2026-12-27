CARD_NAME = "Messaggero di Camazotz"


def when_on_saint_defeated_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.take(c.pick("g", ["Casa dei pipistrelli", "Furia di Camazotz"], True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_saint_defeated_in_battle": when_on_saint_defeated_in_battle}
