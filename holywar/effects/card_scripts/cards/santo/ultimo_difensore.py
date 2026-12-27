CARD_NAME = "Ultimo difensore"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if (
        not value
        and x == u
        and (c.count("s") == 1)
        and c.has("S", "g")
        and c.ask()
        and c.once()
        and c.ban(c.pick("g", "S"))
    ):
        c.cards[u].current_faith = 5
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
