CARD_NAME = "Il prezzo dell'immortalità"


def when_on_counter_removed(c, value):
    if c.mine and c.data["kind"] == "Nettare":
        c.heal(2 * c.amount)


def when_on_card_destroyed_on_field(c, value):
    x = c.x
    if c.mine and c.iscard(x, "A"):
        c.sin(3 * c.counters(x, "Nettare"), False)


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
    "listen:on_counter_removed": when_on_counter_removed,
    "listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field,
}
