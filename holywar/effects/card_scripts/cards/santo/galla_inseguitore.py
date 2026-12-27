CARD_NAME = "Galla inseguitore"


def when_on_card_played(c, value):
    u = c.u
    x = c.x
    if c.mine and c.iscard(x, "Porta del Kur"):
        c.buff(u, 3, 3)


def when_on_card_excommunicated(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Porta del Kur"):
        c.sin(3)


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
    "listen:on_card_played": when_on_card_played,
    "listen:on_card_excommunicated": when_on_card_excommunicated,
}
