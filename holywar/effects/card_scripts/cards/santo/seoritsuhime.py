CARD_NAME = "Seoritsuhime"


def when_on_sin_removed(c, value):
    if not c.mine or not c.once():
        return
    if c.amount >= 5 and c.ask("Distruggere una carta?"):
        c.destroy(c.pick("F"))
    else:
        c.buff(c.pick("S"), -c.amount)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_sin_removed": when_on_sin_removed}
