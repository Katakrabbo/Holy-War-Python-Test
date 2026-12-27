from holywar.effects.card_scripts.operations import Effect

CARD_NAME = "Ascia bipenne"


def on_enter(runtime, engine, owner, source, targets, effect):
    c = Effect(engine, owner, source)
    c.mem["target"] = c.pick("s")


def when_strength(c, value):
    x = c.x
    if x == c.mem.get("target"):
        return value + 5


def when_protected(c, value):
    x = c.x
    if x == c.mem.get("target") and c.name(x) == "Minotauro del Labirinto" and c.enemy_curse():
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
        {"target": {"type": "source_card"}, "effect": {"action": "resolve_ascia_bipenne_enter"}}
    ],
}
ACTION_HANDLERS = {"resolve_ascia_bipenne_enter": on_enter}
RULE_HOOKS = {"listen:strength": when_strength, "listen:protected": when_protected}
