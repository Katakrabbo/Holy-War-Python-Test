CARD_NAME = "Gub-ner Bifronte"


def when_on_card_destroyed_on_field(c, value):
    x = c.x
    if c.mine and c.name(x) == "Token Gub-ner" and c.once():
        c.buff(c.pool("S"), -2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field}
