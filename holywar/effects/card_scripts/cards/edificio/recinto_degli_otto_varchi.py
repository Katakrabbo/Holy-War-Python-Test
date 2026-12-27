from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Recinto degli otto varchi"


def when_on_strength_lost(c, value):
    x = c.x
    if not c.mine and c.owner(c.data["source"]) == c.i:
        c.buff(x, -c.amount)
        if c.zone(x) not in FIELD:
            c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_strength_lost": when_on_strength_lost}
