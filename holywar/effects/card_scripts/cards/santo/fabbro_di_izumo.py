from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Fabbro di Izumo"


def when_on_card_sent_to_graveyard(c, value):
    x = c.x
    if not c.mine or c.origin not in FIELD or (not c.iscard(x, "A")):
        return
    if c.name(x) == "Giara di sake" and c.pool("R") and c.ask("Distruggere un Artefatto?"):
        c.destroy(c.pick("R"))
    else:
        c.buff(c.pick("S"), -3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
