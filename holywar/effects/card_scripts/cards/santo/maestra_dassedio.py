from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Maestra d’assedio"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    a = c.pick("RB")
    c.buff(a, -c.force(u))
    if a and c.zone(a) not in FIELD:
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
RULE_HOOKS = {"listen:on_attack_declared": when_on_attack_declared}
