CARD_NAME = "Canale d’irrigazione"


def when_on_turn_start(c, value):
    if not c.mine:
        return
    for v in c.pool("r"):
        c.add(v, "Acqua")


def when_on_enter_field(c, value):
    u = c.u
    x = c.x
    if c.mine and x != u and c.iscard(x, "A"):
        c.add(x, "Acqua", 2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_start": when_on_turn_start, "listen:on_enter_field": when_on_enter_field}
