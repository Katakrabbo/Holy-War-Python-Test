CARD_NAME = "Monte Mandara"


def when_on_enter_field(c, value):
    u = c.u
    x = c.x
    if c.mine and c.iscard(x, ["Deva", "Asura"]):
        c.add(u, "Nettare", 2)


def when_on_turn_end(c, value):
    u = c.u
    if not c.mine:
        return
    if c.has("Deva") and c.has("Asura"):
        c.add(u, "Nettare", 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_enter_field": when_on_enter_field, "listen:on_turn_end": when_on_turn_end}
