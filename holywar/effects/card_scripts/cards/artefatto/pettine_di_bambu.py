CARD_NAME = "Pettine di bambù"


def when_reaction_target(c, value):
    u = c.u
    x = c.x
    if x in c.pool("s") and c.ask() and c.send(u) and c.take(x) and (c.name(x) == "Kushinada-hime"):
        c.call("Susanoo", "h")


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "target",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:reaction_target": when_reaction_target}
