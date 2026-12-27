CARD_NAME = "Chicco di mais giallo"


def when_on_enter_field(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin == "graveyard"):
        return
    c.summon(c.pick("g", "*Chicco", True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_enter_field": when_on_enter_field}
