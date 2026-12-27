CARD_NAME = "Discepola del Non-Agire"


def when_on_turn_end(c, value):
    if not c.mine:
        return
    if not c.history("on_attack_declared"):
        c.search(["Passo del Non-Agire", "Mano che Cede"], "g")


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
