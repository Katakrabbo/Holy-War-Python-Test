CARD_NAME = "Rama"


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.buff(c.pick("S", lambda v: v != c.target()), -c.force(u))


def when_extra_attack(c, value):
    u = c.u
    x = c.x
    if x == u and c.has("Sita") and (c.attacks(u) < 2):
        return True


def when_activation_block(c, value):
    u = c.u
    if not c.mine and c.turn.get("attacking") == u and c.has("Sita") and c.has("Lakshmana"):
        return "Attivazione bloccata."


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:on_attack_declared": when_on_attack_declared,
    "listen:extra_attack": when_extra_attack,
    "listen:activation_block": when_activation_block,
}
