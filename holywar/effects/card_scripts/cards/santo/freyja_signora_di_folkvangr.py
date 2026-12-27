CARD_NAME = "Freyja, signora di Fólkvangr"


def when_on_saint_defeated_in_battle(c, value):
    x = c.x
    if c.mine and x in c.p.graveyard and c.once():
        c.bottom(x)
        c.heal(4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_saint_defeated_in_battle": when_on_saint_defeated_in_battle}
