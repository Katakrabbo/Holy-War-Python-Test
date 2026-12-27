from holywar.effects.card_scripts.operations import FIELD

CARD_NAME = "Corona della steppa"


def when_strength(c, value):
    x = c.x
    if c.mine and c.name(x) == "Inanna":
        return value + 5


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if (
        x == u
        and c.origin in FIELD.union({"hand"})
        and c.has("Inanna", "h")
        and c.ask()
        and c.once(shared=True)
    ):
        c.call("Inanna", "h")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
}
RULE_HOOKS = {
    "listen:strength": when_strength,
    "listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard,
}
