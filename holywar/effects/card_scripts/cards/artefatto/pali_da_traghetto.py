CARD_NAME = "Pali da traghetto"


def when_prevent(c, value):
    u = c.u
    x = c.x
    if (
        not value
        and x in c.p.defense
        and (c.data["cause"] == "effect")
        and (c.e.effect_controller == c.j)
        and c.ask()
        and c.send(u)
    ):
        c.buff(x, 5)
        return True


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:prevent": when_prevent}
