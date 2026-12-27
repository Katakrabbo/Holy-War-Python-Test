from holywar.effects.card_scripts.operations import Effect, FIELD

CARD_NAME = "Otto tini di Izumo"


def on_activate(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Giara di sake", "lg")


def when_on_card_sent_to_graveyard(c, value):
    u = c.u
    x = c.x
    if c.mine and c.origin in FIELD and (c.name(x) == "Giara di sake"):
        c.add(u, "Tino")
        if (
            c.counters(u, "Tino") >= 2
            and c.has("Yamata no Orochi", "hl")
            and c.ask()
            and c.spend("Tino", 2, [u])
        ):
            c.call("Yamata no Orochi", "hl")


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "auto",
    "on_activate_mode": "scripted",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_activate_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_otto_tini_di_izumo_activate"}}
    ],
    "activate_once_per_turn": True,
}
ACTION_HANDLERS = {"resolve_otto_tini_di_izumo_activate": on_activate}
RULE_HOOKS = {"listen:on_card_sent_to_graveyard": when_on_card_sent_to_graveyard}
