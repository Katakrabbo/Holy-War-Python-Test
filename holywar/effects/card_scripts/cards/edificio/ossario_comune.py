CARD_NAME = "Ossario comune"


def when_on_saint_defeated_in_battle(c, value):
    x = c.x
    if c.once("first" + str(c.actor)):
        c.as_side(c.actor).summon(
            c.as_side(c.actor).pick("g", lambda v: c.iscard(v, "S") and c.base(v) < c.base(x), True)
        )


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_saint_defeated_in_battle": when_on_saint_defeated_in_battle}
