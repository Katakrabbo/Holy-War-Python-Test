CARD_NAME = "Giocatrice della luna"


def when_on_player_equips_card(c, value):
    u = c.u
    if c.passes("Palla di caucciù"):
        c.buff(u, 0, 2, True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_player_equips_card": when_on_player_equips_card}
