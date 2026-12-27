from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Durga, signora del leone"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    if not c.once(shared=True):
        return
    c.destroy_all(c.many("F", c.distinct("s")))


def when_on_this_card_kills_in_battle(c, value):
    u = c.u
    x = c.x
    if not x == u:
        return
    c.buff(c.pool("s"), 0, 4)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_durga_signora_del_leone_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_durga_signora_del_leone_enter": on_enter}
RULE_HOOKS = {"listen:on_this_card_kills_in_battle": when_on_this_card_kills_in_battle}
