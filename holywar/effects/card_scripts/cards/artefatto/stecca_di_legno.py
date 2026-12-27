CARD_NAME = "Stecca di legno"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if (
        not value
        and c.mine
        and c.iscard(x, "S")
        and (c.data["cause"] == "battle")
        and c.ask()
        and c.send(u)
    ):
        c.cards[x].current_faith = 5
        return True


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:prevent": when_prevent}
