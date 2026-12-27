CARD_NAME = "Katashiro di carta"


def when_before_sin(c, value):
    u = c.u
    if c.mine and value and (not c.flags.get("redirecting")) and c.ask():
        c.ban(u)
        c.redirect(value)
        return 0


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:before_sin": when_before_sin}
