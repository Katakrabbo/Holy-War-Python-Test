CARD_NAME = "Lente incrinata"


def when_on_card_excommunicated(c, value):
    x = c.x
    if (
        c.mine
        and c.origin in ("relicario", "deck")
        and c.once()
        and c.p.deck
        and (c.kind(x) == c.kind(c.p.deck[-1]))
    ):
        c.sin(4)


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
