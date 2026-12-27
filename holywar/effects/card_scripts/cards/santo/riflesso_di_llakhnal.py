CARD_NAME = "Riflesso di Llakhnal"


def when_on_turn_end(c, value):
    u = c.u
    if not c.mine:
        return
    if not c.history("on_card_excommunicated"):
        c.ban(u)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_turn_end": when_on_turn_end}
