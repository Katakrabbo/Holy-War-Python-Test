CARD_NAME = "Milpa sacra"


def when_cost(c, value):
    x = c.x
    if c.mine and c.iscard(x, "*Chicco") and (not c.played("*Chicco")):
        return max(0, value - 2)


def when_on_this_card_leaves_field(c, value):
    x = c.x
    if c.mine and c.iscard(x, "*Chicco"):
        c.heal(2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:cost": when_cost, "listen:on_this_card_leaves_field": when_on_this_card_leaves_field}
