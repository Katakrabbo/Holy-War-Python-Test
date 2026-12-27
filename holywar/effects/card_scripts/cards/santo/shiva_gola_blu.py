CARD_NAME = "Shiva, gola blu"


def when_before_sin(c, value):
    u = c.u
    if (
        c.mine
        and value > 0
        and c.iscard(c.data.get("source"), "M")
        and (c.owner(c.data["source"]) == c.i)
        and c.ask()
    ):
        c.buff(u, -3, value)
        return 0


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:before_sin": when_before_sin}
