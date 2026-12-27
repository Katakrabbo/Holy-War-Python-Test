CARD_NAME = "Scheggia vivente di Ykknødar"


def when_on_card_excommunicated(c, value):
    u = c.u
    x = c.x
    if x == u and c.origin in ("relicario", "deck") and (not c.turn.get("bottom:" + u)):
        c.buff(c.pool("S"), -2)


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
