from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Arianna"


def when_on_to_hand(c, value):
    x = c.x
    if c.mine and c.origin in FIELD and c.iscard(x, "S") and c.once() and c.ask():
        c.call(lambda v: c.iscard(v, "S") and c.name(v) != c.name(x), "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_to_hand": when_on_to_hand}
