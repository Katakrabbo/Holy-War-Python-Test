CARD_NAME = "Utnapishtim"


def when_prevent(c, value):
    x = c.x
    if (
        not value
        and c.mine
        and c.iscard(x, "S")
        and (c.total("Acqua") >= 2)
        and c.ask()
        and c.spend("Acqua", 2)
        and c.take(x)
    ):
        return True


def when_on_card_played(c, value):
    x = c.x
    if c.mine and c.name(x) == "Diluvio di Shuruppak":
        c.buff(c.pool("s"), 6)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:prevent": when_prevent, "listen:on_card_played": when_on_card_played}
