from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kurma, sostegno del monte"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Monte Mandara", "l")


def when_prevent(c, value):
    x = c.x
    if c.mine and c.name(x) == "Monte Mandara" and (c.e.effect_controller == c.j):
        return True


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kurma_sostegno_del_monte_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_kurma_sostegno_del_monte_enter": on_enter}
RULE_HOOKS = {"listen:prevent": when_prevent}
