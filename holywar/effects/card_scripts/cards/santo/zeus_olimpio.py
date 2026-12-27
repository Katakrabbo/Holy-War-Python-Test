from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Zeus Olimpio"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    if c.ask():
        c.destroy_all(c.many("F", len(c.move_many(c.many("s", 3, lambda v: v != u, upto=True), "h"))))


def when_on_to_hand(c, value):
    x = c.x
    if (
        c.mine
        and c.origin in FIELD
        and c.iscard(x, "S")
        and c.has("Folgore di Zeus", "g")
        and c.ask()
        and c.once()
    ):
        c.play(c.pick("g", "Folgore di Zeus"), True)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_zeus_olimpio_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_zeus_olimpio_enter": on_enter}
RULE_HOOKS = {"listen:on_to_hand": when_on_to_hand}
