CARD_NAME = "Sete d'immortalità"


def when_on_this_card_deals_damage(c, value):
    x = c.x
    if c.mine and c.iscard(x, "S"):
        c.add(c.pick("r"), "Nettare", c.amount)


def when_on_turn_end(c, value):
    if not c.mine:
        return
    c.sin(c.total("Nettare"), False)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:on_this_card_deals_damage": when_on_this_card_deals_damage,
    "listen:on_turn_end": when_on_turn_end,
}
