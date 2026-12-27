from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Dumuzi"


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if not (x == u and c.origin in FIELD):
        return
    if c.has(["Inanna", "Geshtinanna"], "g") and c.ask() and c.once(shared=True):
        c.call(["Inanna", "Geshtinanna"], "g")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
