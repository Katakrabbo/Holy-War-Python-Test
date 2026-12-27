CARD_NAME = "Sentinella del Labirinto"


def destruction_immunity(c, value):
    u = c.u
    x = c.x
    if x and x == c.front(u) and c.cards[c.data["source"]].owner == c.j:
        return True


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "defense"):
        return
    c.draw(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:destruction_immunity": destruction_immunity, "listen:on_position_changed": when_on_position_changed}
