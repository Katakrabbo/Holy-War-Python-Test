from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Shimenawa"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.mem["target"] = c.pick("s")


def when_protected(c, value):
    x = c.x
    if x == c.mem.get("target") and c.enemy_curse():
        return True


def when_on_sin_removed(c, value):
    if c.mine:
        c.buff(c.mem.get("target"), 0, 3)


SCRIPT = {
    "chain_mode": "manual",
    "chain_event": None,
    "on_play_mode": "noop",
    "on_enter_mode": "scripted",
    "on_activate_mode": "auto",
    "triggered_effects": [],
    "on_play_actions": [],
    "on_enter_actions": [
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_shimenawa_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_shimenawa_enter": on_enter}
RULE_HOOKS = {"listen:protected": when_protected, "listen:on_sin_removed": when_on_sin_removed}
