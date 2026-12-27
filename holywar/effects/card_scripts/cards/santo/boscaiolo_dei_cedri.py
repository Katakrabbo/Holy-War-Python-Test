CARD_NAME = "Boscaiolo dei cedri"


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.destroy(c.pick("RB"))
    if c.has("Ascia dei cedri"):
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
RULE_HOOKS = {"listen:on_this_card_kills_in_battle": when_on_this_card_kills_in_battle}
