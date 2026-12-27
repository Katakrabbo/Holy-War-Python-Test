CARD_NAME = "Scriba delle piene"


def when_on_counter_removed(c, value):
    if c.mine and c.data["kind"] == "Acqua" and c.once():
        c.draw(min(3, c.amount))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_counter_removed": when_on_counter_removed}
