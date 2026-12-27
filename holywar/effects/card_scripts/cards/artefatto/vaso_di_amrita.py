from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Vaso di amrita"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    u = c.u
    c.add(u, "Nettare", 2)


def when_prevent(c, value):
    u = c.u
    x = c.x
    if (
        not value
        and c.mine
        and c.iscard(x, "S")
        and (c.counters(u, "Nettare") >= 2)
        and c.ask()
        and c.spend("Nettare", 2, [u])
    ):
        return c.save(x, c.base(x))


SCRIPT = {
    "chain_mode": "reaction",
    "chain_event": "field",
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_vaso_di_amrita_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_vaso_di_amrita_enter": on_enter}
RULE_HOOKS = {"listen:prevent": when_prevent}
