CARD_NAME = "Telesterion di Eleusi"


def when_strength(c, value):
    x = c.x
    if c.mine and c.iscard(x, "*Eleusi"):
        return value + 4


def when_on_turn_start(c, value):
    if not c.mine:
        return
    if c.ask():
        c.call("Seme di melagrana", "lg")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:strength": when_strength, "listen:on_turn_start": when_on_turn_start}
