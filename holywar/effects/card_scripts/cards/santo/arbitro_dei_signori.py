CARD_NAME = "Arbitro dei Signori"


def when_on_player_equips_card(c, value):
    if c.changed("Palla di caucciù") and c.once():
        c.buff(c.pick("R"), -2)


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
