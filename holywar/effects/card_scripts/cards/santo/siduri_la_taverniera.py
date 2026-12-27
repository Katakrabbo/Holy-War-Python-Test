CARD_NAME = "Siduri, la taverniera"


def when_on_turn_end(c, value):
    if not c.mine:
        return
    a = c.pair()
    c.buff(a, 4)
    if set(map(c.name, a)) == {"Gilgamesh", "Enkidu"}:
        c.heal(6)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_end": when_on_turn_end}
