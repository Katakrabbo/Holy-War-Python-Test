CARD_NAME = "Yata no Kagami"


def when_reaction_target(c, value):
    x = c.x
    if x in c.pool("s") and c.once() and c.ask():
        c.cancel()
        c.destroy(c.data.get("source"))
        if c.has("Amaterasu"):
            c.sin(8)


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
