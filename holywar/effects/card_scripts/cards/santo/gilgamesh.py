CARD_NAME = "Gilgamesh"


def when_strength(c, value):
    u = c.u
    x = c.x
    if x in (u, c.back(u)) and c.name(c.back(u)) == "Enkidu":
        return value + 6


def when_aura(c, value):
    u = c.u
    x = c.x
    if x in (u, c.back(u)) and c.name(c.back(u)) == "Enkidu":
        return value + 6


def when_extra_attack(c, value):
    u = c.u
    x = c.x
    if x == u and c.has("Enkidu", "g") and (c.attacks(u) < 2):
        return True


def when_on_attack_declared(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    if c.has("Enkidu", "g"):
        c.heal(5)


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
    "listen:strength": when_strength,
    "listen:aura": when_aura,
    "listen:extra_attack": when_extra_attack,
    "listen:on_attack_declared": when_on_attack_declared,
}
