CARD_NAME = "Arjuna, fratello Pandava"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    a = c.pick("S", lambda v: v != c.target() or c.has("Krishna, auriga di Arjuna"))
    c.buff(a, -3 * c.distinct("sg", "Pandava"))


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_attack_declared": when_on_attack_declared}
