from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Collana di lapislazzuli"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if x == u and c.origin in FIELD.union({"hand"}) and c.once(shared=True):
        c.draw(2)


def when_on_card_played(c, value):
    x = c.x
    if c.mine and c.iscard(x, "Porta del Kur"):
        c.heal(3)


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
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
    "listen:on_card_played": when_on_card_played,
}
