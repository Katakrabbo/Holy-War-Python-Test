CARD_NAME = "Traghettatore del Guado"


def when_both_drawn(c, value):
    a = c.pick("H", other=True)
    c.bottom(a)
    c.e.rng.shuffle(c.q.deck)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:both_drawn": when_both_drawn}
