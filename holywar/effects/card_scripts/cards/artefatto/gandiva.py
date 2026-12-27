CARD_NAME = "Gandiva"


def when_strength(c, value):
    x = c.x
    if c.mine and c.name(x) == "Arjuna, fratello Pandava":
        return value + 6


def when_extra_attack(c, value):
    x = c.x
    if c.mine and c.name(x) == "Arjuna, fratello Pandava" and (c.attacks(x) < 2):
        return True


def when_on_card_destroyed_on_field(c, value):
    if (
        not c.mine
        and c.data.get("reason") == "effect"
        and (c.name(c.e.effect_source) == "Arjuna, fratello Pandava")
    ):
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
RULE_HOOKS = {
    "listen:strength": when_strength,
    "listen:extra_attack": when_extra_attack,
    "listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field,
}
