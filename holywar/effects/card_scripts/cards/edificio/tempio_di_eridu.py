from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Tempio di Eridu"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.call("Canale d’irrigazione", "l")


def when_on_counter_removed(c, value):
    if c.mine and c.data["kind"] == "Acqua":
        c.sin(c.amount)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_tempio_di_eridu_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_tempio_di_eridu_enter": on_enter}
RULE_HOOKS = {"listen:on_counter_removed": when_on_counter_removed}
