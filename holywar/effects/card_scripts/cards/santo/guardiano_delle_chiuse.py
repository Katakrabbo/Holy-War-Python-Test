CARD_NAME = "Guardiano delle chiuse"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not c.mine and c.target() and c.total("Acqua") and c.ask() and c.spend("Acqua", 1):
        c.cancel()
        if u in c.p.defense:
            c.buff(x, -4)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_attack_declared": when_on_attack_declared}
