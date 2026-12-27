CARD_NAME = "Vedetta di Argo"


def when_on_position_changed(c, value):
    u = c.u
    x = c.x
    if x != u or not c.once(shared=True) or (not c.p.deck):
        return
    a = c.p.deck[-1]
    if c.iscard(a, "Argonauta") and c.ask():
        c.summon(a)
    else:
        c.take(a)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_position_changed": when_on_position_changed}
