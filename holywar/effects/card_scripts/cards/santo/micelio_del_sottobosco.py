CARD_NAME = "Micelio del sottobosco"


def when_on_card_destroyed_on_field(c, value):
    u = c.u
    x = c.x
    if c.mine and c.iscard(x, "*Albero") and c.once() and c.ask():
        c.buff(u, -1)
        c.draw()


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
