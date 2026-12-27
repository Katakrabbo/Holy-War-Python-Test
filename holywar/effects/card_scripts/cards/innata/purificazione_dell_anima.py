from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Purificazione dell'anima"


def on_play(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.p.sin = 30


def when_on_sin_removed(c, value):
    if c.mine:
        c.sin(c.amount)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "scripted",
    "on_enter_mode": "auto",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_purificazione_dell_anima_play"}}
    ],
}
ACTION_HANDLERS = {"resolve_purificazione_dell_anima_play": on_play}
RULE_HOOKS = {"listen:on_sin_removed": when_on_sin_removed}
