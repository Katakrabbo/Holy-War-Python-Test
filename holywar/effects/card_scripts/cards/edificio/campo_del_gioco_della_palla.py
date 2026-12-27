CARD_NAME = "Campo del gioco della palla"


def when_on_turn_start(c, value):
    if not c.mine:
        return
    if not c.equipped("Palla di caucciù"):
        c.take(c.pick("g", "Palla di caucciù", True))


def when_on_player_equips_card(c, value):
    if c.mine and c.name(c.data["equipment"]) == "Palla di caucciù":
        c.heal(2)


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
    "listen:on_turn_start": when_on_turn_start,
    "listen:on_player_equips_card": when_on_player_equips_card,
}
