CARD_NAME = "Custode della frattura"


def when_on_card_excommunicated(c, value):
    x = c.x
    if (
        c.mine
        and c.origin in ("relicario", "deck")
        and c.iscard(x, "A")
        and c.once()
        and c.ask()
        and c.summon(x)
    ):
        c.sin(3, False)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_excommunicated": when_on_card_excommunicated}
