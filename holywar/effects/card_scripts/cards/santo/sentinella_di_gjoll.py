CARD_NAME = "Sentinella di Gjöll"


def when_protected(c, value):
    u = c.u
    x = c.x
    if not c.mine and u in c.p.attack and (c.zone(x) == "graveyard") and c.iscard(x, "S"):
        return True


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:protected": when_protected}
