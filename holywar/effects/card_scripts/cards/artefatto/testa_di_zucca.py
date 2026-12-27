CARD_NAME = "Testa di zucca"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if not value and x in c.p.attack and (c.data["cause"] == "battle") and c.destroy(u):
        c.cards[x].current_faith = 1
        return True


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:prevent": when_prevent}
