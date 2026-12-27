CARD_NAME = "Uovo di Ya-ner"


def when_on_turn_start(c, value):
    u = c.u
    if not c.mine:
        return
    if c.destroy(u):
        c.token("Token Gub-ner")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_start": when_on_turn_start}
