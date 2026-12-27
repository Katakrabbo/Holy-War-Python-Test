CARD_NAME = "Oceano di latte"


def when_on_enter_field(c, value):
    if c.mine and c.has("Deva") and c.has("Asura") and c.once() and c.ask():
        c.call("Vasuki", "lg")


def when_on_counter_removed(c, value):
    if c.mine and c.data["kind"] == "Nettare":
        c.heal(2 * c.amount)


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
    "listen:on_enter_field": when_on_enter_field,
    "listen:on_counter_removed": when_on_counter_removed,
}
