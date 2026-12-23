CARD_NAME = "Egida di Atena"


def when_reaction_target(c, value):
    u = c.u
    x = c.x
    if c.kind(x) in ("Santo", "Artefatto", "Edificio") and c.ask() and c.send(u):
        c.cancel()
        c.destroy(c.data.get("source"))


SCRIPT = {
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:reaction_target": when_reaction_target}
