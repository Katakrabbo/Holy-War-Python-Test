CARD_NAME = "Pescatore del Fiume Pu"


def when_both_drawn(c, value):
    u = c.u
    if u in c.p.defense and c.once():
        c.buff(u, 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:both_drawn": when_both_drawn}
