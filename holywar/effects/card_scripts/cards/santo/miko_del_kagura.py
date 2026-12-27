CARD_NAME = "Miko del Kagura"


def when_on_blessing_played(c, value):
    u = c.u
    x = c.x
    if c.mine and u in c.p.defense and c.iscard(x, "Kagura"):
        c.buff(c.pool("s"), 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_blessing_played": when_on_blessing_played}
