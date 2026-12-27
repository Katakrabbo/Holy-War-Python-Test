CARD_NAME = "Baldr"


def when_battle_damage(c, value):
    u = c.u
    if c.data["target"] == u and c.once():
        return 0


def when_on_card_destroyed_on_field(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.draw()
    c.draw(1, True)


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
    "listen:battle_damage": when_battle_damage,
    "listen:on_card_destroyed_on_field": when_on_card_destroyed_on_field,
}
