CARD_NAME = "Fólkvangr"


def when_on_turn_end(c, value):
    if not c.mine:
        return
    if c.distinct("g", "S") >= 3:
        c.take(c.pick("g", lambda a: c.iscard(a, "S") and c.rarity(a) <= 3, True))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_end": when_on_turn_end}
