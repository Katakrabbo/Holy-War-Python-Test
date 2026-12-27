CARD_NAME = "Sekhmet, la Leonessa"


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    if c.ask():
        (c.sin if c.ask("Infliggere Peccato invece di rimuoverlo?") else c.heal)(3)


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
