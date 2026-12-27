CARD_NAME = "Messaggero di Hel"


def when_on_saint_defeated_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    if c.p.deck and c.ask("Mandare " + c.name(c.p.deck[-1]) + " al cimitero?"):
        c.send(c.p.deck[-1])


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
