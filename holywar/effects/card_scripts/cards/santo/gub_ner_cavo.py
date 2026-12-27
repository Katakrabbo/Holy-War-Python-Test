CARD_NAME = "Gub-ner Cavo"


def when_strength(c, value):
    u = c.u
    x = c.x
    if x == u and c.has("Token Gub-ner", "sS"):
        return value + 2


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:strength": when_strength}
