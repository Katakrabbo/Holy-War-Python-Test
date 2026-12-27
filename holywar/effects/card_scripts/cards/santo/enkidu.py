from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Enkidu"


def when_battle_damage(c, value):
    u = c.u
    if c.front(u) and c.front(u) == c.data["target"]:
        c.buff(u, -value)
        return 0


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    c.search("Viaggio oltre le acque della morte")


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
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
