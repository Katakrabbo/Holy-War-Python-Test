from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Hunahpu"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.reveal(5, "Ixbalanque")


def when_on_player_equips_card(c, value):
    if c.receives("Palla di caucciù") and c.once():
        c.draw()


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_hunahpu_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_hunahpu_enter": on_enter}
RULE_HOOKS = {"listen:on_player_equips_card": when_on_player_equips_card}
