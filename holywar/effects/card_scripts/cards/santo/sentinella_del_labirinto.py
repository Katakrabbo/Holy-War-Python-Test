CARD_NAME = "Sentinella del Labirinto"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if x and x == c.front(u) and (c.data["cause"] == "effect") and (c.e.effect_controller == c.j):
        return True


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "defense"):
        return
    c.draw(2)


SCRIPT = {
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:prevent": when_prevent, "listen:on_position_changed": when_on_position_changed}
