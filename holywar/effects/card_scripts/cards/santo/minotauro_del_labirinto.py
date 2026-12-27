CARD_NAME = "Minotauro del Labirinto"


def when_final_strength(c, value):
    u = c.u
    x = c.x
    if x == u and u in c.p.attack and (c.count("a") == 1):
        return value * 2


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.take(c.pick("Ss", lambda v: v != u, True))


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
    "listen:final_strength": when_final_strength,
    "listen:on_this_card_kills_in_battle": when_on_this_card_kills_in_battle,
}
