from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ixbalanque"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search("Hunahpu", "g")


def when_on_player_equips_card(c, value):
    if c.receives("Palla di caucciù"):
        c.buff(c.pick("S"), -2)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ixbalanque_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ixbalanque_enter": on_enter}
RULE_HOOKS = {"listen:on_player_equips_card": when_on_player_equips_card}
