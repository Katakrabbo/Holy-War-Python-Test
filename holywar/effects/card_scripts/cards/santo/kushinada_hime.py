from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Kushinada-hime"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.search(["Susanoo", "Yamata no Orochi"])


def when_prevent(c, value):
    x = c.x
    if (
        not value
        and c.mine
        and c.iscard(x, "S")
        and c.has("Giara di sake")
        and c.ask()
        and c.once()
        and c.send(c.pick("r", "Giara di sake"))
    ):
        return c.save(x)


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_kushinada_hime_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_kushinada_hime_enter": on_enter}
RULE_HOOKS = {"listen:prevent": when_prevent}
