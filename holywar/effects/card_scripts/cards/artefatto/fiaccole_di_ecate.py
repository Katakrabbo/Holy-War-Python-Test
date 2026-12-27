CARD_NAME = "Fiaccole di Ecate"


def when_on_enter_field(c, value):
    x = c.x
    if c.mine and c.origin == "graveyard" and c.iscard(x, "S"):
        c.buff(c.pool("S") if c.name(x) == "Persefone" else c.pick("S"), -4)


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
